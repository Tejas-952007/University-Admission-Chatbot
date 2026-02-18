# =============================================================================
#
#   TVIT Admission Chatbot — Main Backend Server
#   Created by: Tejas
#
#   What does this file do?
#   ─────────────────────────────────────────────────────────────────────────
#   This is the "brain" of the chatbot. It runs a small web server (Flask)
#   that listens for questions from the chat interface, figures out the best
#   answer, and sends it back.
#
#   How does it find answers?
#   ─────────────────────────────────────────────────────────────────────────
#   It uses a two-step approach (called RAG — Retrieval-Augmented Generation):
#
#   Step 1 — Look in our own Knowledge Base (knowledge_base.json)
#             This is like a FAQ sheet. If the question matches something
#             we already know, we answer instantly — no AI needed.
#
#   Step 2 — Ask Google Gemini (AI)
#             If the question is complex or not in our FAQ, we send it to
#             Google's AI. But first, we trim down the FAQ to only the
#             relevant parts (using ScaleDown AI) so we don't waste tokens.
#
#   Think of it like a smart customer service agent who:
#     - First checks their handbook (Knowledge Base)
#     - If not found, calls their expert (Gemini AI) with a short brief
#
# =============================================================================

import os
import logging
import time
import json
import re
import random
import difflib

# We need 'requests' to make HTTP calls to ScaleDown AI.
# We wrap it in try/except so the app still works even if it's not installed.
try:
    import requests
except ImportError:
    requests = None

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS                          # Allows browser to talk to this server
from flask_limiter import Limiter                    # Prevents spam (rate limiting)
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv                       # Reads our secret keys from .env file


# =============================================================================
#   STEP 0 — Load Configuration
#   Read all settings from the .env file (API keys, model names, etc.)
# =============================================================================

load_dotenv(override=True)  # override=True means .env values always win over system env vars

# Set up logging so we can see what's happening in the terminal
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger("AdmissionBot")


class Config:
    """
    All configurable settings for the chatbot, loaded from the .env file.

    Why use a class instead of plain variables?
    → It groups everything neatly, and you can find/change any setting in one place.

    Non-technical explanation:
    → Think of this as the "settings panel" of the chatbot. You can change
      things like which AI model to use, how many messages per minute to allow,
      and whether to use ScaleDown compression — all from the .env file.
    """

    # ── Server ────────────────────────────────────────────────────────────────
    PORT = int(os.getenv("PORT", 5000))                    # Which port to run on (default: 5000)

    # ── Google Gemini (the AI that generates answers) ─────────────────────────
    GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")           # Your Gemini API key from Google AI Studio

    # ── Rate Limiting (prevents abuse) ────────────────────────────────────────
    # Storage for rate limit counters. "memory://" = stored in RAM (fine for single server).
    # For production with multiple servers, use "redis://" instead.
    RATE_LIMIT_STORAGE_URI = os.getenv("RATE_LIMIT_STORAGE_URI", "memory://")
    RATE_LIMIT = "20 per minute"                           # Max 20 messages per user per minute

    # ── Gemini Circuit Breaker ────────────────────────────────────────────────
    # If Gemini fails (e.g. network error), we pause calling it for this many seconds
    # to avoid hammering a broken service. Like a "cooling off" period.
    GEMINI_BACKOFF_SECONDS = int(os.getenv("GEMINI_BACKOFF_SECONDS", "120"))

    # ── ScaleDown AI (compresses our knowledge base before sending to Gemini) ─
    # ScaleDown removes irrelevant text from the context, saving tokens and money.
    SCALEDOWN_API_KEY        = os.getenv("SCALEDOWN_API_KEY")
    SCALEDOWN_API_URL        = os.getenv("SCALEDOWN_API_URL", "https://api.scaledown.xyz")
    SCALEDOWN_RATE           = os.getenv("SCALEDOWN_RATE", "auto")    # "auto" = let ScaleDown decide
    SCALEDOWN_MODEL          = os.getenv("SCALEDOWN_MODEL")           # Which LLM to optimize tokens for
    SCALEDOWN_TIMEOUT_SECONDS = float(os.getenv("SCALEDOWN_TIMEOUT_SECONDS", "10"))
    SCALEDOWN_BACKOFF_SECONDS = int(os.getenv("SCALEDOWN_BACKOFF_SECONDS", "60"))

    # ── Local Knowledge Base Settings ─────────────────────────────────────────
    # Should we try the local FAQ first before calling Gemini? (Saves API quota)
    LOCAL_KB_FIRST = os.getenv("LOCAL_KB_FIRST", "1") == "1"

    # How confident do we need to be in a local match before using it directly?
    # Score 4.0+ = very confident → answer from local KB, skip Gemini
    LOCAL_KB_MIN_SCORE = float(os.getenv("LOCAL_KB_MIN_SCORE", "4.0"))

    # Minimum score to even consider a local match (below this = ignore it)
    LOCAL_KB_MATCH_MIN_SCORE = float(os.getenv("LOCAL_KB_MATCH_MIN_SCORE", "2.0"))

    # Set to True to print KB match details in the terminal (useful for debugging)
    LOCAL_KB_DEBUG = os.getenv("LOCAL_KB_DEBUG", "0") == "1"

    # Maximum length of a user's message (prevents very long inputs)
    MAX_MESSAGE_LENGTH = 500


# =============================================================================
#   STEP 1 — Create the Flask Web App
#   Flask is a lightweight Python web framework. It handles incoming HTTP
#   requests (like when the user sends a message) and sends back responses.
# =============================================================================

app = Flask(__name__)
CORS(app)  # Allow the browser (frontend) to talk to this backend from any origin

# Set up rate limiting — prevents a single user from spamming the chatbot
try:
    # Check if the configured storage backend is supported
    from limits.storage.registry import SCHEMES as _SUPPORTED_SCHEMES
    _scheme = (Config.RATE_LIMIT_STORAGE_URI.split(":", 1)[0] or "").strip()
    _storage_uri = (
        Config.RATE_LIMIT_STORAGE_URI
        if _scheme in _SUPPORTED_SCHEMES
        else "memory://"
    )
    if _storage_uri != Config.RATE_LIMIT_STORAGE_URI:
        logger.warning(
            "Rate limit storage '%s' not supported — falling back to memory://",
            Config.RATE_LIMIT_STORAGE_URI,
        )
except Exception:
    _storage_uri = "memory://"

limiter = Limiter(get_remote_address, app=app, storage_uri=_storage_uri)


# =============================================================================
#   STEP 2 — Connect to Google Gemini AI
#   Gemini is the AI that generates natural-language answers when our local
#   knowledge base doesn't have a confident match.
# =============================================================================

gemini_client = None  # Will hold the Gemini connection once initialized

try:
    from google import genai
    if Config.GOOGLE_API_KEY:
        gemini_client = genai.Client(api_key=Config.GOOGLE_API_KEY)
        logger.info("✅ Google Gemini connected successfully.")
    else:
        logger.warning("⚠️  GEMINI_API_KEY is missing. AI responses will be unavailable.")
except Exception as error:
    logger.error("❌ Could not connect to Google Gemini: %s", error)


# ── Gemini Circuit Breaker ────────────────────────────────────────────────────
# If Gemini keeps failing, we temporarily stop trying to call it.
# This prevents the chatbot from hanging on every request when Gemini is down.

_gemini_paused_until = 0.0  # Timestamp until which Gemini calls are paused


def is_gemini_available() -> bool:
    """Returns True if Gemini is connected and not currently paused."""
    return gemini_client is not None and time.time() >= _gemini_paused_until


def pause_gemini(seconds: int = 120) -> None:
    """
    Temporarily pause Gemini calls for the given number of seconds.
    Called automatically when Gemini returns an error, to avoid hammering it.
    """
    global _gemini_paused_until
    _gemini_paused_until = time.time() + max(0, int(seconds))
    logger.warning("⏸️  Gemini paused for %d seconds due to an error.", seconds)


# =============================================================================
#   STEP 3 — ScaleDown AI (Token Compression)
#
#   What is ScaleDown?
#   ──────────────────
#   When we send our knowledge base to Gemini, it can be very large (thousands
#   of words). ScaleDown AI reads the user's question and removes all the parts
#   of the knowledge base that are NOT relevant to that question.
#
#   Example:
#   User asks: "What is the hostel fee?"
#   ScaleDown removes: everything about courses, placements, clubs, etc.
#   Result: Gemini only sees the hostel-related content → cheaper + faster.
#
#   This is like giving a new employee only the relevant page of the manual
#   instead of the entire 200-page document.
# =============================================================================

_scaledown_paused_until = 0.0  # Timestamp until which ScaleDown calls are paused


def is_scaledown_available() -> bool:
    """Returns True if ScaleDown is configured and not currently paused."""
    return (
        requests is not None
        and bool(Config.SCALEDOWN_API_KEY)
        and time.time() >= _scaledown_paused_until
    )


def pause_scaledown(seconds: int) -> None:
    """Temporarily pause ScaleDown calls after a failure."""
    global _scaledown_paused_until
    _scaledown_paused_until = time.time() + max(0, int(seconds))
    logger.warning("⏸️  ScaleDown paused for %d seconds due to an error.", seconds)


def compress_context_with_scaledown(context: str, user_question: str, model: str = None) -> dict | None:
    """
    Send a large block of text (context) to ScaleDown AI for compression.

    ScaleDown reads the user's question and intelligently removes parts of the
    context that are not relevant to that question. This saves tokens when
    sending the context to Gemini.

    Parameters:
        context       : The large text to compress (e.g., our knowledge base JSON)
        user_question : The user's question — ScaleDown uses this to decide what to keep
        model         : The target LLM model name (helps ScaleDown count tokens correctly)

    Returns:
        A dictionary with the compressed text and stats, or None if compression failed.

    What the ScaleDown API returns:
        {
          "results": {
            "compressed_prompt": "...the trimmed text...",
            "original_prompt_tokens": 500,
            "compressed_prompt_tokens": 120,
            "compression_ratio": 0.24
          },
          "latency_ms": 73,
          "model_used": "gemini-2.5-flash"
        }
    """
    # Don't even try if ScaleDown isn't configured or is currently paused
    if not is_scaledown_available() or not context:
        return None

    api_base_url = (Config.SCALEDOWN_API_URL or "").rstrip("/")
    if not api_base_url:
        return None

    endpoint = f"{api_base_url}/compress/raw/"

    # HTTP headers required by the ScaleDown API
    headers = {
        "x-api-key": Config.SCALEDOWN_API_KEY,
        "content-type": "application/json",
    }

    # The request body we send to ScaleDown
    request_body = {
        "context":   context,           # The large text to compress
        "prompt":    user_question or "",  # The user's question (guides compression)
        "scaledown": {"rate": Config.SCALEDOWN_RATE},  # "auto" = ScaleDown decides compression level
    }

    # Optionally tell ScaleDown which LLM we're targeting (for accurate token counting)
    target_model = model or Config.SCALEDOWN_MODEL
    if target_model:
        request_body["model"] = target_model

    try:
        response = requests.post(
            endpoint,
            headers=headers,
            json=request_body,
            timeout=Config.SCALEDOWN_TIMEOUT_SECONDS
        )
        response.raise_for_status()  # Raises an error if HTTP status is 4xx or 5xx

        api_data = response.json() if response.content else {}

        # ── Parse the API Response ────────────────────────────────────────────
        # The ScaleDown API wraps its main data inside a "results" key.
        # We extract it and return a clean, flat dictionary.
        if isinstance(api_data, dict):
            inner = api_data.get("results", {})
            compressed_text = inner.get("compressed_prompt") or api_data.get("compressed_prompt")

            if compressed_text:
                return {
                    "compressed_prompt":        compressed_text,
                    "original_prompt_tokens":   inner.get("original_prompt_tokens",
                                                    api_data.get("total_original_tokens")),
                    "compressed_prompt_tokens": inner.get("compressed_prompt_tokens",
                                                    api_data.get("total_compressed_tokens")),
                    "compression_ratio":        inner.get("compression_ratio",
                                                    api_data.get("request_metadata", {}).get("average_compression_ratio")),
                    "latency_ms":               api_data.get("latency_ms"),
                    "request_metadata":         api_data.get("request_metadata", {}),
                }

        logger.warning("ScaleDown returned a response without 'compressed_prompt': %s", str(api_data)[:200])

    except Exception as error:
        logger.warning("ScaleDown compression failed: %s", error)

    # If we get here, something went wrong — pause ScaleDown to avoid repeated failures
    pause_scaledown(Config.SCALEDOWN_BACKOFF_SECONDS)
    return None


# =============================================================================
#   STEP 4 — Knowledge Base (Local FAQ)
#
#   The knowledge base is a JSON file (knowledge_base.json) that contains
#   pre-written answers to common questions about the college.
#
#   Structure of knowledge_base.json:
#   {
#     "intents": [
#       {
#         "tag": "fees",
#         "patterns": ["what is the fee", "how much does it cost", ...],
#         "responses": ["The annual fee is ₹1,30,000..."]
#       },
#       ...
#     ]
#   }
#
#   Each "intent" is a topic. "patterns" are example questions users might ask.
#   "responses" are the answers we give.
# =============================================================================

# Cache: stores the loaded knowledge base in memory so we don't read the file
# on every single request. Auto-reloads if the file is modified.
_kb_cache = {"file_modified_time": None, "data": None}


def load_knowledge_base() -> dict | None:
    """
    Load the knowledge base from knowledge_base.json.

    Uses a simple cache: if the file hasn't changed since last load,
    return the cached version. If the file was modified (e.g., you edited it),
    reload it automatically — no server restart needed!

    Returns the knowledge base as a Python dictionary, or None if it can't be loaded.
    """
    kb_file_path = os.path.join(os.path.dirname(__file__), "knowledge_base.json")

    try:
        current_modified_time = os.path.getmtime(kb_file_path)
    except Exception:
        return None  # File doesn't exist or can't be accessed

    # If we already have it loaded and the file hasn't changed, use the cached version
    if _kb_cache["data"] is not None and _kb_cache["file_modified_time"] == current_modified_time:
        return _kb_cache["data"]

    # File is new or was modified — reload it
    try:
        with open(kb_file_path, "r") as file:
            _kb_cache["data"] = json.load(file)
            _kb_cache["file_modified_time"] = current_modified_time
            logger.info("📚 Knowledge base reloaded (%d intents).",
                        len(_kb_cache["data"].get("intents", [])))
    except Exception as error:
        logger.error("Failed to load knowledge_base.json: %s", error)
        return None

    return _kb_cache["data"]


def normalize_word(word: str) -> str:
    """
    Simplify a word for comparison by lowercasing and removing plural 's'.

    Examples:
        "Fees"   → "fee"
        "courses" → "course"
        "IT"     → "it"

    This helps match "fees" with "fee", "courses" with "course", etc.
    """
    word = word.lower()
    if len(word) > 3 and word.endswith("s"):
        word = word[:-1]
    return word


def convert_html_to_markdown(text: str) -> str:
    """
    Convert simple HTML tags in our knowledge base responses to Markdown.

    Why? Our knowledge base stores responses with HTML formatting (like <br> for
    line breaks and <a href="..."> for links). The chat interface displays Markdown,
    so we convert before sending.

    Conversions:
        <br> or <br/>          →  newline
        <a href="URL">TEXT</a> →  [TEXT](URL)

    Example:
        Input:  "Fee: ₹1,30,000<br>Contact: <a href='mailto:x@y.com'>Email Us</a>"
        Output: "Fee: ₹1,30,000\nContact: [Email Us](mailto:x@y.com)"
    """
    if not text:
        return ""

    # Replace <br> tags with actual newlines
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)

    # Replace <a href="URL">LABEL</a> with [LABEL](URL)
    def replace_link(match: re.Match) -> str:
        url   = match.group(1).strip()
        label = re.sub(r"\s+", " ", match.group(2).strip())
        return f"[{label}]({url})" if url and label else label or url

    text = re.sub(
        r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',
        replace_link,
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )

    # Clean up extra spaces and blank lines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    return text


def find_best_kb_match(user_message: str) -> dict | None:
    """
    Search the knowledge base for the best matching answer to the user's question.

    This is the "Retrieval" part of RAG. It scores every intent in the knowledge
    base and returns the one that best matches the user's question.

    How scoring works (higher = better match):
    ┌─────────────────────────────────────────────────────────────┐
    │  +10.0  Exact match (user typed the pattern exactly)        │
    │  + 4.0  Pattern is a substring of the user's message        │
    │  + 4.0  Word overlap (how many words match)                 │
    │  + 2.0  String similarity (handles small typos)             │
    │  + 4.0  Per-word fuzzy match (handles misspellings)         │
    │  + 0.6  Character overlap (tiny tiebreaker)                 │
    │  × 0.3  Penalty for very short patterns on long queries     │
    └─────────────────────────────────────────────────────────────┘

    Returns:
        A dict with "answer", "tag", and "score" if a good match is found.
        Returns None if no match is confident enough.
    """
    if not user_message:
        return None

    kb_data = load_knowledge_base()
    if not kb_data:
        return None

    intents = kb_data.get("intents", [])
    if not intents:
        return None

    # Normalize the user's query for comparison
    query = user_message.lower().strip()
    query_word_set  = {normalize_word(w) for w in re.findall(r"[a-z0-9]+", query)}
    query_word_list = [normalize_word(w) for w in re.findall(r"[a-z0-9]+", query)]

    def score_pattern(pattern: str) -> float:
        """
        Calculate how well a single pattern matches the user's query.
        Returns a score from 0.0 (no match) to 10.0 (perfect match).
        """
        p = (pattern or "").lower().strip()
        if not p:
            return 0.0

        # Perfect match — highest possible score
        if p == query:
            return 10.0

        score = 0.0

        # Signal 1: Is the pattern a substring of the query?
        # e.g. query = "what is the fee structure", pattern = "fee structure" → match!
        if p in query:
            score += 4.0

        # Signal 2: Word overlap — how many words do they share?
        # e.g. query words = {fee, structure}, pattern words = {fee} → 100% overlap
        pattern_words     = [normalize_word(w) for w in re.findall(r"[a-z0-9]+", p)]
        pattern_word_set  = set(pattern_words)
        if pattern_word_set:
            shared_words = len(query_word_set & pattern_word_set)
            score += (shared_words / max(len(pattern_word_set), 1)) * 4.0

        # Signal 3: String similarity (only for short patterns or short queries)
        # This catches small variations like "fee" vs "fees", "hostel" vs "hostle"
        # We skip this for long queries to avoid slow computation.
        if len(p) <= 25 or len(query_word_list) <= 2:
            score += difflib.SequenceMatcher(None, p, query).ratio() * 2.0

        # Signal 4: Per-word fuzzy matching (only for single-word queries)
        # This catches misspellings like "scholership" → "scholarship"
        # We only do this for single-word queries to keep it fast.
        if len(query_word_list) == 1 and pattern_words:
            best_similarity = 0.0
            typed_word = query_word_list[0]
            for pattern_word in pattern_words[:8]:  # Check up to 8 pattern words
                # Only compare words of similar length (avoids false positives)
                if abs(len(typed_word) - len(pattern_word)) <= 3:
                    similarity = difflib.SequenceMatcher(None, typed_word, pattern_word).ratio()
                    if similarity > best_similarity:
                        best_similarity = similarity
            # A similarity of 0.75+ means it's likely a misspelling of the same word
            if best_similarity >= 0.75:
                score += (best_similarity - 0.5) * 8.0  # Scales: 0.75→+2.0, 1.0→+4.0

        # Signal 5: Character overlap (tiny tiebreaker for close scores)
        if len(p) >= 4 and len(query) >= 4:
            shared_chars = len(set(p) & set(query))
            score += min(shared_chars / 16.0, 0.6)

        # Penalty: Very short patterns (like "hi", "ok") should not match long queries
        if len(p) <= 3 and len(query) > 6:
            score *= 0.3

        return score

    # Find the intent with the highest score across all its patterns
    best_intent = None
    best_score  = 0.0

    for intent in intents:
        patterns = intent.get("patterns", [])
        if not isinstance(patterns, list) or not patterns:
            continue

        # The intent's score = the best score among all its patterns
        intent_score = max(score_pattern(str(p)) for p in patterns)

        if intent_score > best_score:
            best_score  = intent_score
            best_intent = intent

    # Reject if the score is too low — better to ask Gemini than give a wrong answer
    if not best_intent or best_score < Config.LOCAL_KB_MATCH_MIN_SCORE:
        return None

    responses = best_intent.get("responses", [])
    if not isinstance(responses, list) or not responses:
        return None

    # Pick a random response from the list (adds variety)
    raw_response = random.choice(responses)
    tag          = str(best_intent.get("tag") or "")
    clean_answer = convert_html_to_markdown(str(raw_response))

    if Config.LOCAL_KB_DEBUG:
        logger.info("KB match: tag='%s', score=%.2f", tag, best_score)

    return {"answer": clean_answer, "tag": tag, "score": float(best_score)}


# =============================================================================
#   STEP 5 — Build the System Prompt for Gemini
#
#   When we call Gemini, we don't just send the user's question.
#   We also send a "system prompt" — a set of instructions that tells Gemini:
#     - Who it is (TVIT Admission Assistant)
#     - What knowledge it has (the filtered knowledge base)
#     - How to format its answers
#
#   This is the "Augmentation" part of RAG.
# =============================================================================

def filter_knowledge_base_by_query(kb_data: dict, user_query: str) -> dict:
    """
    Filter the knowledge base to only include intents relevant to the user's query.

    Why filter? The full knowledge base has 40+ topics. If a user asks about fees,
    we don't need to send Gemini the content about sports, clubs, or ragging policy.
    Sending only relevant content = fewer tokens = cheaper + faster Gemini calls.

    How it works:
    1. Split the user's query into individual words
    2. For each intent, check if any of its patterns share words with the query
    3. Always keep "critical" intents (greetings, bot name, etc.) regardless

    Example:
        Query: "what is the hostel fee"
        Query words: {"what", "is", "the", "hostel", "fee"}
        → Keeps: hostel intent, fees intent, greeting intent
        → Removes: placement intent, clubs intent, sports intent, etc.
    """
    if not user_query:
        return kb_data  # No query = return everything

    query_words = set(user_query.lower().split())

    # These intents are always included regardless of the query
    # (because they handle meta-questions like "who are you?", "thanks", etc.)
    always_include_tags = {"greeting", "creator", "name", "task", "salutaion", "swear", "random"}

    relevant_intents = []

    for intent in kb_data.get("intents", []):
        tag = intent.get("tag", "")

        # Always include critical intents
        if tag in always_include_tags:
            relevant_intents.append(intent)
            continue

        # Check if the intent's tag appears in the query
        if tag.lower() in user_query.lower():
            relevant_intents.append(intent)
            continue

        # Check if any pattern shares at least one word with the query
        is_relevant = False
        for pattern in intent.get("patterns", []):
            pattern_words = set(pattern.lower().split())
            if query_words & pattern_words:  # Set intersection — any shared word?
                is_relevant = True
                break

        if is_relevant:
            relevant_intents.append(intent)

    logger.info(
        "KB filtered: %d → %d intents for query: '%s'",
        len(kb_data.get("intents", [])),
        len(relevant_intents),
        user_query[:60]
    )

    return {"intents": relevant_intents}


def build_gemini_system_prompt(user_message: str = "") -> tuple[str, dict]:
    """
    Build the full system prompt to send to Gemini, along with compression stats.

    This function:
    1. Loads the knowledge base
    2. Filters it to only relevant intents (based on the user's question)
    3. Optionally compresses it further using ScaleDown AI
    4. Wraps everything in a clear instruction prompt for Gemini

    Returns:
        (system_prompt_string, stats_dictionary)

    The stats dictionary contains:
        - full_count:       How many intents were in the original KB
        - compressed_count: How many intents remain after filtering
        - scaledown:        Token stats from ScaleDown (if used), or None
    """
    stats = {
        "full_count":       0,
        "compressed_count": 0,
        "scaledown":        None,
    }

    try:
        # Load the full knowledge base from file
        kb_file_path = os.path.join(os.path.dirname(__file__), "knowledge_base.json")
        with open(kb_file_path, "r") as f:
            kb_data = json.load(f)

        stats["full_count"] = len(kb_data.get("intents", []))

        # Filter to only relevant intents based on the user's question
        if user_message:
            kb_data = filter_knowledge_base_by_query(kb_data, user_message)

        stats["compressed_count"] = len(kb_data.get("intents", []))

        # Convert the filtered knowledge base to a JSON string for the prompt
        knowledge_base_text = json.dumps(kb_data, indent=2)

        # Further compress using ScaleDown AI (if available and configured)
        # ScaleDown removes even more irrelevant text at the token level
        if user_message:
            scaledown_result = compress_context_with_scaledown(
                context=knowledge_base_text,
                user_question=user_message,
                model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
            )
            if scaledown_result:
                stats["scaledown"] = {
                    "original_prompt_tokens":   scaledown_result.get("original_prompt_tokens"),
                    "compressed_prompt_tokens": scaledown_result.get("compressed_prompt_tokens"),
                    "latency_ms":               scaledown_result.get("latency_ms"),
                    "compression_rate":         scaledown_result.get("compression_rate"),
                }
                logger.info(
                    "ScaleDown: %s → %s tokens (latency: %sms)",
                    stats["scaledown"]["original_prompt_tokens"],
                    stats["scaledown"]["compressed_prompt_tokens"],
                    stats["scaledown"]["latency_ms"],
                )
                # Use the compressed text instead of the full filtered KB
                knowledge_base_text = scaledown_result.get("compressed_prompt", knowledge_base_text)

    except Exception as error:
        logger.error("Error building system prompt: %s", error)
        knowledge_base_text = "Error: Could not load knowledge base."

    # Build the final system prompt that Gemini will receive
    system_prompt = f"""
You are the Official Admission Assistant for TechVision Institute of Technology (TVIT).
Your role is to help students and parents with their admission-related questions in a
friendly, professional, and accurate manner.

### KNOWLEDGE BASE
The following is the college's knowledge base. Use ONLY this information to answer questions.
Do not make up information that is not present here.

{knowledge_base_text}

### HOW TO ANSWER
1. Find the most relevant section in the knowledge base for the user's question.
2. Use the information from that section to form your answer.
3. Format your answer clearly using Markdown:
   - Use **bold** for important terms and numbers.
   - Use bullet points (- item) for lists.
   - Use tables where appropriate.
4. Convert any HTML in the knowledge base to Markdown:
   - <br> → new line
   - <a href="URL">TEXT</a> → [TEXT](URL)
5. Keep your answer concise and friendly. End with an offer to help further if appropriate.
6. If the question is not covered in the knowledge base, say so politely and suggest
   contacting the admissions office directly.
"""

    return system_prompt, stats


# =============================================================================
#   STEP 6 — Session Storage
#   We keep a short history of each conversation so Gemini has context.
#   (Like how a human remembers what was said earlier in the conversation.)
# =============================================================================

# Dictionary mapping session_id → list of recent messages
# Each message is: {"role": "user" or "assistant", "content": "..."}
conversation_sessions = {}


# =============================================================================
#   STEP 7 — AI Service
#   This is the main logic that decides HOW to answer each user message.
#   It tries the local KB first, then falls back to Gemini.
# =============================================================================

class AIService:
    """
    Handles the full pipeline for generating a chatbot response.

    Decision flow:
    ┌─────────────────────────────────────────────────────────────────────┐
    │  User sends a message                                               │
    │       ↓                                                             │
    │  Search local Knowledge Base (fast, free, no API call)             │
    │       ↓                                                             │
    │  Score ≥ 4.0? → Answer directly from KB (done!)                   │
    │       ↓ (score too low or no match)                                 │
    │  Gemini available? → Build prompt → Call Gemini → Return answer    │
    │       ↓ (Gemini unavailable or failed)                              │
    │  Use KB answer if any, or return a helpful fallback message        │
    └─────────────────────────────────────────────────────────────────────┘
    """

    @staticmethod
    def get_response(conversation_history: list) -> tuple[dict, int]:
        """
        Generate a response for the latest user message in the conversation.

        Parameters:
            conversation_history: List of {"role": ..., "content": ...} dicts

        Returns:
            (response_dict, http_status_code)
            response_dict has keys: "response" and "analytics"
        """
        latest_message = conversation_history[-1]["content"] if conversation_history else ""

        # ── Try Local Knowledge Base First ────────────────────────────────────
        # This is fast (no network call) and free (no API quota used).
        kb_match = find_best_kb_match(latest_message)
        kb_answer = kb_match["answer"] if kb_match else None
        kb_tag    = kb_match.get("tag") if kb_match else None
        kb_score  = kb_match.get("score", 0.0) if kb_match else 0.0

        # If the KB match is very confident, use it directly — no need for Gemini
        if Config.LOCAL_KB_FIRST and kb_answer and kb_score >= Config.LOCAL_KB_MIN_SCORE:
            return {
                "response":  kb_answer,
                "analytics": {
                    "latency":      "instant (local)",
                    "tokens_saved": f"100% (answered from local KB: {kb_tag or 'match'})"
                },
            }, 200

        # ── Gemini Not Available ──────────────────────────────────────────────
        # If Gemini isn't configured or is currently paused, use KB or fallback message
        if not is_gemini_available():
            if kb_answer:
                return {
                    "response":  kb_answer,
                    "analytics": {
                        "latency":      "instant (local)",
                        "tokens_saved": f"100% (Gemini unavailable, using local KB: {kb_tag or 'match'})"
                    },
                }, 200

            return {
                "response": (
                    "I'm not connected to Google AI right now, and I couldn't find that "
                    "in my local knowledge base.\n\n"
                    "You can ask me about:\n"
                    "- Admission process & eligibility\n"
                    "- Fees & scholarships\n"
                    "- Required documents\n"
                    "- Courses & branches\n"
                    "- Hostel & campus facilities\n"
                    "- Contact information"
                ),
                "analytics": {"latency": "local", "tokens_saved": "N/A"},
            }, 200

        # ── Call Gemini AI ────────────────────────────────────────────────────
        try:
            # Build the system prompt (includes filtered + compressed knowledge base)
            system_prompt, compression_stats = build_gemini_system_prompt(latest_message)

            # Calculate how many tokens we saved by filtering the KB locally
            intents_removed = compression_stats["full_count"] - compression_stats["compressed_count"]
            estimated_tokens_saved = intents_removed * 50  # ~50 tokens per intent on average
            compression_percent = (
                int((intents_removed / compression_stats["full_count"]) * 100)
                if compression_stats["full_count"] > 0
                else 0
            )
            tokens_saved_label = f"~{estimated_tokens_saved} tokens ({compression_percent}% local filter)"

            # Add ScaleDown stats if it was used
            sd_stats = compression_stats.get("scaledown")
            if isinstance(sd_stats, dict):
                orig = sd_stats.get("original_prompt_tokens")
                comp = sd_stats.get("compressed_prompt_tokens")
                if isinstance(orig, int) and isinstance(comp, int) and orig > 0:
                    sd_percent = int((1 - comp / orig) * 100)
                    tokens_saved_label += f" + ScaleDown {orig}→{comp} tokens ({sd_percent}%)"

            # Combine the system prompt with the user's actual question
            full_prompt = f"{system_prompt}\n\nStudent's Question: {latest_message}"

            # Try the primary model, then fall back to a backup model if it fails
            primary_model  = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            fallback_model = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-2.0-flash-lite")
            models_to_try  = [m for m in [primary_model, fallback_model] if m]

            gemini_response = None
            last_error      = None
            start_time      = time.time()

            for model_name in models_to_try:
                try:
                    gemini_response = gemini_client.models.generate_content(
                        model=model_name,
                        contents=full_prompt
                    )
                    if gemini_response:
                        logger.info("✅ Gemini responded using model: %s", model_name)
                        break  # Got a response — stop trying other models
                except Exception as model_error:
                    last_error = model_error
                    logger.warning("Gemini model '%s' failed: %s", model_name, model_error)

            # If all models failed, raise the last error to trigger the fallback below
            if gemini_response is None and last_error:
                raise last_error

            latency_ms = (time.time() - start_time) * 1000

            if gemini_response and gemini_response.text:
                return {
                    "response":  gemini_response.text,
                    "analytics": {
                        "latency":      f"{latency_ms:.0f}ms",
                        "tokens_saved": tokens_saved_label,
                    },
                }, 200
            else:
                return {"error": "Gemini returned an empty response."}, 500

        except Exception as error:
            # Log the error (full traceback only if DEBUG_ERRORS=1 in .env)
            if os.getenv("DEBUG_ERRORS", "0") == "1":
                logger.exception("Gemini API error")
            else:
                logger.error("Gemini API error: %s", error)

            # Pause Gemini to avoid hammering it while it's having issues
            pause_gemini(Config.GEMINI_BACKOFF_SECONDS)

            # Graceful fallback: if we have a KB answer, use it
            fallback_match = find_best_kb_match(latest_message)
            if fallback_match and fallback_match.get("answer"):
                return {
                    "response":  fallback_match["answer"],
                    "analytics": {
                        "latency":      "fallback (local KB)",
                        "tokens_saved": f"N/A (Gemini error, used local KB: {fallback_match.get('tag', 'match')})",
                    },
                }, 200

            # Last resort: a helpful message telling the user what they can ask
            return {
                "response": (
                    "I'm having trouble connecting to Google AI right now. "
                    "I can still help you with questions from my local knowledge base!\n\n"
                    "Try asking about:\n"
                    "- Admission process & eligibility\n"
                    "- Fees & scholarships\n"
                    "- Required documents\n"
                    "- Courses & branches\n"
                    "- Hostel & campus facilities\n"
                    "- Contact information"
                ),
                "analytics": {"latency": "fallback", "tokens_saved": "N/A"},
            }, 200


# =============================================================================
#   STEP 8 — API Routes (Endpoints)
#   These are the URLs that the frontend (index.html) calls to interact
#   with the chatbot backend.
# =============================================================================

@app.route("/")
def serve_homepage():
    """Serve the main chat interface (index.html)."""
    return send_from_directory(".", "index.html")


@app.route("/api/knowledge")
def get_knowledge_base():
    """
    Return the full knowledge base as JSON.
    Used by the frontend dashboard to display topics and intents.
    """
    try:
        kb_file_path = os.path.join(os.path.dirname(__file__), "knowledge_base.json")
        if os.path.exists(kb_file_path):
            with open(kb_file_path, "r") as f:
                return jsonify(json.load(f)), 200
        return jsonify({"error": "Knowledge base file not found."}), 404
    except Exception as error:
        return jsonify({"error": str(error)}), 500


@app.route("/chat", methods=["POST"])
@limiter.limit(Config.RATE_LIMIT)
def chat_endpoint():
    """
    Main chat endpoint. Receives a user message and returns a chatbot response.

    Expected request body (JSON):
        {
            "message":    "What is the hostel fee?",
            "session_id": "user-abc123"   (optional, for conversation history)
        }

    Response body (JSON):
        {
            "response":  "The hostel fee is ₹95,000/year...",
            "analytics": {
                "latency":      "342ms",
                "tokens_saved": "~200 tokens (60% local filter)"
            }
        }
    """
    request_data = request.json or {}
    user_message = request_data.get("message", "").strip()
    session_id   = request_data.get("session_id", "default")

    # Validate the message
    if not user_message:
        return jsonify({"error": "Please send a message."}), 400

    if len(user_message) > Config.MAX_MESSAGE_LENGTH:
        return jsonify({
            "error": f"Message is too long. Please keep it under {Config.MAX_MESSAGE_LENGTH} characters."
        }), 413

    # Initialize conversation history for new sessions
    if session_id not in conversation_sessions:
        conversation_sessions[session_id] = []

    # Add the user's message to the conversation history
    conversation_sessions[session_id].append({"role": "user", "content": user_message})

    # Keep only the last 6 messages (3 exchanges) to avoid sending too much history to Gemini
    conversation_sessions[session_id] = conversation_sessions[session_id][-6:]

    # Get the chatbot's response
    result, status_code = AIService.get_response(conversation_sessions[session_id])

    # Save the assistant's response to history (for context in future messages)
    if status_code == 200 and "response" in result:
        conversation_sessions[session_id].append({
            "role":    "assistant",
            "content": result["response"]
        })

    return jsonify(result), status_code


@app.route("/health")
def health_check():
    """
    Health check endpoint. Returns server status.
    Useful for monitoring tools to verify the server is running.
    """
    return jsonify({
        "status":         "healthy",
        "gemini_ready":   is_gemini_available(),
        "scaledown_ready": is_scaledown_available(),
        "timestamp":      time.time(),
    })


# ── Error Handlers ────────────────────────────────────────────────────────────
# These return clean JSON error messages instead of HTML error pages

@app.errorhandler(404)
def handle_not_found(error):
    return jsonify({"error": "Endpoint not found. Check the URL and try again."}), 404


@app.errorhandler(429)
def handle_rate_limit(error):
    return jsonify({"error": f"Too many requests. Please slow down. ({error.description})"}), 429


@app.errorhandler(500)
def handle_server_error(error):
    return jsonify({"error": "Something went wrong on the server. Please try again."}), 500


# =============================================================================
#   START THE SERVER
#   When you run `python app.py`, this block executes and starts the web server.
# =============================================================================

if __name__ == "__main__":
    logger.info("🚀 TVIT Admission Chatbot starting on port %d...", Config.PORT)
    logger.info("   Gemini AI:  %s", "✅ Ready" if is_gemini_available() else "❌ Not configured")
    logger.info("   ScaleDown:  %s", "✅ Ready" if is_scaledown_available() else "⚠️  Not configured (optional)")
    logger.info("   Local KB:   ✅ Ready")
    logger.info("   Open in browser: http://localhost:%d", Config.PORT)
    app.run(debug=True, host="0.0.0.0", port=Config.PORT)
