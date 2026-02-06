# ==========================================
#  College Admission Chatbot Backend
#  Created by: Tejas
#  Description: A Flask-based AI chatbot for handling college admission queries
#  using Google Gemini and a local knowledge base.
# ==========================================

import os
import logging
import time
import json
import re
import random
import difflib

# Import third-party libraries safely
try:
    import requests  # type: ignore
except Exception:  # pragma: no cover
    requests = None

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

# --- Configuration & Logging ---
# Load environment variables from .env file
load_dotenv(override=True)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("AdmissionBot-Backend")

class Config:
    PORT = int(os.getenv("PORT", 5000))
    # Aapki provided Google API Key
    GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
    # Supported schemes depend on the `limits` backend. Common ones: memory://, redis://, mongodb://, memcached://
    RATE_LIMIT_STORAGE_URI = os.getenv("RATE_LIMIT_STORAGE_URI", "memory://")
    GEMINI_BACKOFF_SECONDS = int(os.getenv("GEMINI_BACKOFF_SECONDS", "120"))
    SCALEDOWN_API_KEY = os.getenv("SCALEDOWN_API_KEY")
    SCALEDOWN_API_URL = os.getenv("SCALEDOWN_API_URL", "https://api.scaledown.xyz")
    SCALEDOWN_RATE = os.getenv("SCALEDOWN_RATE", "auto")
    SCALEDOWN_MODEL = os.getenv("SCALEDOWN_MODEL")  # optional
    SCALEDOWN_TIMEOUT_SECONDS = float(os.getenv("SCALEDOWN_TIMEOUT_SECONDS", "10"))
    SCALEDOWN_BACKOFF_SECONDS = int(os.getenv("SCALEDOWN_BACKOFF_SECONDS", "60"))
    LOCAL_KB_FIRST = os.getenv("LOCAL_KB_FIRST", "1") == "1"
    LOCAL_KB_MIN_SCORE = float(os.getenv("LOCAL_KB_MIN_SCORE", "4.0"))
    LOCAL_KB_MATCH_MIN_SCORE = float(os.getenv("LOCAL_KB_MATCH_MIN_SCORE", "2.0"))
    LOCAL_KB_DEBUG = os.getenv("LOCAL_KB_DEBUG", "0") == "1"
    MAX_MESSAGE_LENGTH = 500
    RATE_LIMIT = "20 per minute"

# --- App Setup ---
app = Flask(__name__)
CORS(app)
try:
    # Validate storage URI scheme; fall back to memory:// if unsupported.
    from limits.storage.registry import SCHEMES as _LIMITS_SCHEMES

    _scheme = (Config.RATE_LIMIT_STORAGE_URI.split(":", 1)[0] or "").strip()
    _storage_uri = Config.RATE_LIMIT_STORAGE_URI if _scheme in _LIMITS_SCHEMES else "memory://"
    if _storage_uri != Config.RATE_LIMIT_STORAGE_URI:
        logger.warning(
            "⚠️ Unsupported RATE_LIMIT_STORAGE_URI=%s. Falling back to memory://",
            Config.RATE_LIMIT_STORAGE_URI,
        )
except Exception:
    _storage_uri = "memory://"

limiter = Limiter(get_remote_address, app=app, storage_uri=_storage_uri)


# --- Google Gemini Setup ---
client = None
try:
    from google import genai
    if Config.GOOGLE_API_KEY:
        client = genai.Client(api_key=Config.GOOGLE_API_KEY)
        # Validation check (optional, but good to have)
        logger.info("✅ Google Gemini Client Initialized Successfully")
    else:
        logger.warning("⚠️ GEMINI_API_KEY missing. Chat responses will be unavailable.")
except Exception as e:
    logger.error(f"❌ Gemini Setup Failed: {e}")

# Simple circuit-breaker: if Gemini fails (e.g. no DNS/internet), stop calling it for a bit.
_GEMINI_DISABLED_UNTIL = 0.0


def _gemini_enabled() -> bool:
    global _GEMINI_DISABLED_UNTIL
    return client is not None and time.time() >= _GEMINI_DISABLED_UNTIL


def _disable_gemini_temporarily(seconds: int = 120) -> None:
    global _GEMINI_DISABLED_UNTIL
    _GEMINI_DISABLED_UNTIL = time.time() + max(0, int(seconds))


# --- Scaledown.ai Context Compression (Optional) ---
_SCALEDOWN_DISABLED_UNTIL = 0.0


def _scaledown_enabled() -> bool:
    global _SCALEDOWN_DISABLED_UNTIL
    return (
        requests is not None
        and bool(Config.SCALEDOWN_API_KEY)
        and time.time() >= _SCALEDOWN_DISABLED_UNTIL
    )


def _disable_scaledown_temporarily(seconds: int) -> None:
    global _SCALEDOWN_DISABLED_UNTIL
    _SCALEDOWN_DISABLED_UNTIL = time.time() + max(0, int(seconds))


def _scaledown_compress_context(context: str, prompt: str, model: str | None = None) -> dict | None:
    """
    Compress a large context using Scaledown.ai. Returns API json (must include `compressed_prompt`).
    Falls back to None on any error.
    """
    if not _scaledown_enabled() or not context:
        return None

    base = (Config.SCALEDOWN_API_URL or "").rstrip("/")
    if not base:
        return None

    url = f"{base}/compress/raw/"
    headers = {
        "x-api-key": Config.SCALEDOWN_API_KEY,
        "content-type": "application/json",
    }
    payload: dict = {
        "context": context,
        "prompt": prompt or "",
        "scaledown": {"rate": Config.SCALEDOWN_RATE},
    }
    chosen_model = model or Config.SCALEDOWN_MODEL
    if chosen_model:
        payload["model"] = chosen_model

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=Config.SCALEDOWN_TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json() if resp.content else {}
        if isinstance(data, dict) and data.get("compressed_prompt"):
            return data
        logger.warning("Scaledown response missing `compressed_prompt`.")
    except Exception as e:
        logger.warning("Scaledown compression failed: %s", e)

    _disable_scaledown_temporarily(Config.SCALEDOWN_BACKOFF_SECONDS)
    return None


def _html_to_markdown(text: str) -> str:
    """Convert our tiny subset of HTML (<br>, <a href=...>) into Markdown."""
    if not text:
        return ""

    # Normalize <br> tags to newlines
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)

    # Convert anchors to markdown links.
    # Example: <a href="URL" ...>TEXT</a> -> [TEXT](URL)
    def _link_repl(match: re.Match) -> str:
        url = match.group(1).strip()
        label = re.sub(r"\s+", " ", match.group(2).strip())
        return f"[{label}]({url})" if url and label else label or url

    text = re.sub(
        r'<a[^>]*href=["\\\']([^"\\\']+)["\\\'][^>]*>(.*?)</a>',
        _link_repl,
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )

    # Collapse excessive whitespace (spaces/tabs)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


_KB_CACHE: dict = {"mtime": None, "data": None}


def _get_kb_data() -> dict | None:
    """Load and cache knowledge_base.json (auto-reloads if file changes)."""
    json_path = os.path.join(os.path.dirname(__file__), "knowledge_base.json")
    try:
        mtime = os.path.getmtime(json_path)
    except Exception:
        return None

    if _KB_CACHE["data"] is None or _KB_CACHE["mtime"] != mtime:
        try:
            with open(json_path, "r") as f:
                _KB_CACHE["data"] = json.load(f)
                _KB_CACHE["mtime"] = mtime
        except Exception as e:
            logger.error("Local KB load failed: %s", e)
            return None

    return _KB_CACHE["data"]


def find_best_match_in_kb(user_message: str) -> dict | None:
    """
    Searches the local knowledge base (JSON) for a matching intent.
    
    How it works:
    1. Tokenizes the user's message.
    2. Compares it against 'patterns' in the JSON data.
    3. Calculates a score based on exact matches, partial matches, and fuzzy similarity.
    4. Returns the best response if the score exceeds a threshold.
    """
    if not user_message:
        return None

    kb_data = _get_kb_data()
    if not kb_data:
        return None

    intents = kb_data.get("intents", [])
    if not isinstance(intents, list) or not intents:
        return None

    query = user_message.lower().strip()

    def _norm_token(t: str) -> str:
        t = t.lower()
        # tiny stemming: placements -> placement, fees -> fee
        if len(t) > 3 and t.endswith("s"):
            t = t[:-1]
        return t

    query_words = {_norm_token(t) for t in re.findall(r"[a-z0-9]+", query)}

    def _score_pattern(pattern: str) -> float:
        p = (pattern or "").lower().strip()
        if not p:
            return 0.0
        if p == query:
            return 10.0
        score = 0.0
        if p in query:
            score += 4.0
        # Similarity signal (helps with punctuation/small typos)
        score += difflib.SequenceMatcher(None, p, query).ratio() * 2.0
        p_words = {_norm_token(t) for t in re.findall(r"[a-z0-9]+", p)}
        if p_words:
            overlap = len(query_words & p_words)
            score += (overlap / max(len(p_words), 1)) * 3.0
        # Tiny fuzzy signal for short phrases (keeps things snappy, no heavy deps)
        if len(p) >= 4 and len(query) >= 4:
            common = len(set(p) & set(query))
            score += min(common / 10.0, 1.0)
        return score

    best_intent = None
    best_score = 0.0

    for intent in intents:
        patterns = intent.get("patterns", [])
        if not isinstance(patterns, list) or not patterns:
            continue
        intent_score = 0.0
        for p in patterns:
            intent_score = max(intent_score, _score_pattern(str(p)))
        if intent_score > best_score:
            best_score = intent_score
            best_intent = intent

    # Threshold to avoid nonsense matches
    if not best_intent or best_score < Config.LOCAL_KB_MATCH_MIN_SCORE:
        return None

    responses = best_intent.get("responses", [])
    if not isinstance(responses, list) or not responses:
        return None

    raw = random.choice(responses)
    tag = str(best_intent.get("tag") or "")
    answer = _html_to_markdown(str(raw))
    if Config.LOCAL_KB_DEBUG:
        logger.info("Local KB match: tag=%s score=%.2f", tag, best_score)
    return {"answer": answer, "tag": tag, "score": float(best_score)}

# Session Storage
sessions = {}

# --- SYSTEM CONTEXT (Hardcoded Data for Stability) ---
# --- Helper: Smart Context Compression (Local RAG) ---
def compress_knowledge_base(kb_data, user_query):
    """
    Filters the knowledge base to only include intents relevant to the user's query.
    This mimics 'scaledown.ai' behavior to save tokens and quota.
    """
    if not user_query:
        return kb_data

    user_words = set(user_query.lower().split())
    
    # Always include these essential intents (names/branding)
    critical_tags = {'greeting', 'creator', 'name', 'task', 'salutaion', 'swear', 'random'}
    
    relevant_intents = []
    
    for intent in kb_data.get('intents', []):
        # Check if this intent is critical
        if intent['tag'] in critical_tags:
            relevant_intents.append(intent)
            continue
            
        # Check if any user word matches tags or patterns
        # Simple keyword matching usually works well for this scale
        is_relevant = False
        
        # Check tag
        if intent['tag'].lower() in user_query.lower():
            is_relevant = True
        
        # Check patterns logic
        if not is_relevant:
            for pattern in intent['patterns']:
                pattern_words = set(pattern.lower().split())
                # If there's significant overlap (e.g. 'fees' in 'what are fees')
                if user_words & pattern_words: 
                    is_relevant = True
                    break
        
        if is_relevant:
            relevant_intents.append(intent)
    
    # If we found relevant specific intents, return only those + critical
    # If we found nothing specific, we might need to fallback to full DB or a generic subset.
    # For safety, if very few intents matched (only critical), maybe user used synonyms we missed.
    # But to save quota, strictly limiting is better.
    
    logger.info(f"Context Compressed: {len(kb_data['intents'])} -> {len(relevant_intents)} intents")
    
    return {"intents": relevant_intents}

def get_system_context(user_message=""):
    stats = {"full_count": 0, "compressed_count": 0, "scaledown": None}
    try:
        json_path = os.path.join(os.path.dirname(__file__), 'knowledge_base.json')
        with open(json_path, 'r') as f:
            kb_data = json.load(f)
            
        stats['full_count'] = len(kb_data.get('intents', []))
        
        # Apply Compression
        if user_message:
            kb_data = compress_knowledge_base(kb_data, user_message)
            
        stats['compressed_count'] = len(kb_data.get('intents', []))
            
        data_str = json.dumps(kb_data, indent=2)

        # Optional: Scaledown.ai compression on the already-filtered DATA_SHEET
        # Only run if we have an actual user query to anchor the compression.
        if user_message:
            scaledown_resp = _scaledown_compress_context(
                context=data_str,
                prompt=user_message,
                model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
            )
            if scaledown_resp:
                stats["scaledown"] = {
                    "original_prompt_tokens": scaledown_resp.get("original_prompt_tokens"),
                    "compressed_prompt_tokens": scaledown_resp.get("compressed_prompt_tokens"),
                    "latency_ms": scaledown_resp.get("latency_ms"),
                    "compression_rate": scaledown_resp.get("compression_rate"),
                }
                try:
                    logger.info(
                        "Scaledown compressed context: %s -> %s tokens (rate=%s, latency=%sms)",
                        stats["scaledown"]["original_prompt_tokens"],
                        stats["scaledown"]["compressed_prompt_tokens"],
                        stats["scaledown"]["compression_rate"],
                        stats["scaledown"]["latency_ms"],
                    )
                except Exception:
                    pass
                data_str = scaledown_resp.get("compressed_prompt", data_str)
    except Exception as e:
        logger.error(f"Error loading knowledge base: {e}")
        data_str = "Error loading data."

    prompt = f"""
    You are the Official Admission Assistant for TechVision Institute of Technology (TVIT).
    Your goal is to help students and parents with their queries professionally and warmly.
    
    ### KNOWLEDGE BASE (Context)
    
    {data_str}
    
    ### INSTRUCTIONS
    1. The DATA_SHEET is a list of 'intents', where each intent has 'patterns' (what user asks) and 'responses' (what you should answer).
    2. Match the user's query to the most relevant intent based on the 'patterns'.
    3. Use the corresponding 'responses' as the source for your answer.
    4. The source responses contain HTML (like <br>, <a href=...>). You MUST convert this HTML to clear Markdown.
       - Convert <br> to newlines.
       - Convert <a href="URL">TEXT</a> to [TEXT](URL).
    5. If asked about lists (like requirements, steps), format them as Markdown lists or tables.
    6. Be friendly and concise.
    """
    return prompt, stats

# --- API Service Layer ---
class AIService:
    @staticmethod
    def get_chat_response(history):
        try:
            latest_user_msg = history[-1]["content"] if history else ""
            
            # Check local knowledge base first for common questions
            local_match = find_best_match_in_kb(latest_user_msg)
            local_answer = local_match["answer"] if local_match else None
            local_tag = local_match.get("tag") if local_match else None
            local_score = local_match.get("score", 0.0) if local_match else 0.0

            # Cost/speed optimization: if we can confidently answer from the local KB, do it.
            if Config.LOCAL_KB_FIRST and local_answer and local_score >= Config.LOCAL_KB_MIN_SCORE:
                return {
                    "response": local_answer,
                    "analytics": {"latency": "local", "tokens_saved": f"N/A (Local KB: {local_tag or 'match'})"},
                }, 200

            # If Gemini isn't configured, keep the app usable with KB answers.
            if not _gemini_enabled():
                if local_answer:
                    return {
                        "response": local_answer,
                        "analytics": {"latency": "local", "tokens_saved": f"N/A (Local KB: {local_tag or 'match'})"},
                    }, 200
                return {
                    "response": "I’m not configured with Google AI right now, and I couldn’t find that in my local knowledge base.\n\nTry asking about:\n- admissions process\n- fees\n- required documents\n- scholarships\n- college timings\n- contact information",
                    "analytics": {"latency": "local", "tokens_saved": "N/A (Local KB)"},
                }, 200

            # 1. System Instruction Load karein
            system_instruction, stats = get_system_context(latest_user_msg)
            
            # Estimate tokens: ~50 tokens per intent block on average
            intents_removed = stats['full_count'] - stats['compressed_count']
            est_tokens_saved = intents_removed * 50 
            
            # Calculate Percentage (e.g. 80% Compressed)
            compression_pct = 0
            if stats['full_count'] > 0:
                compression_pct = int((intents_removed / stats['full_count']) * 100)

            tokens_saved_label = f"{est_tokens_saved} ({compression_pct}% Local)"
            sd = stats.get("scaledown") if isinstance(stats, dict) else None
            if isinstance(sd, dict):
                orig_toks = sd.get("original_prompt_tokens")
                comp_toks = sd.get("compressed_prompt_tokens")
                if isinstance(orig_toks, int) and isinstance(comp_toks, int) and orig_toks > 0:
                    sd_pct = int((1 - (comp_toks / orig_toks)) * 100)
                    tokens_saved_label += f" | Scaledown {orig_toks}->{comp_toks} ({sd_pct}%)"

            
            # 2. Last user message + System Context combine karein
            last_message = history[-1]['content']
            full_prompt = f"{system_instruction}\n\nUser Query: {last_message}"

            start_time = time.time()
            
            # 3. Generate Content using new SDK (try primary + fallback model)
            primary_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            fallback_model = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-2.0-flash-lite")
            models_to_try = [m for m in [primary_model, fallback_model] if m]

            response = None
            last_error = None
            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=full_prompt
                    )
                    if response:
                        break
                except Exception as model_error:
                    last_error = model_error
                    logger.error(f"Gemini model error for {model_name}: {model_error}")

            if response is None and last_error:
                raise last_error
            
            latency = (time.time() - start_time) * 1000
            
            if response and response.text:
                return {
                    "response": response.text,
                    "analytics": {
                        "latency": f"{latency:.0f}ms",
                        "tokens_saved": tokens_saved_label
                    }
                }, 200
            else:
                return {"error": "Empty response from AI"}, 500

        except Exception as e:
            if os.getenv("DEBUG_ERRORS", "0") == "1":
                logger.exception("Gemini API Error")
            else:
                logger.error("Gemini API Error: %s", e)

            _disable_gemini_temporarily(Config.GEMINI_BACKOFF_SECONDS)
            # Soft-fallback to local KB so the chatbot keeps working even if Gemini fails.
            latest_user_msg = history[-1]["content"] if history else ""
            local_match = find_best_match_in_kb(latest_user_msg)
            if local_match and local_match.get("answer"):
                return {
                    "response": local_match["answer"],
                    "analytics": {
                        "latency": "fallback",
                        "tokens_saved": f"N/A (Local KB: {local_match.get('tag') or 'match'})",
                    },
                }, 200

            debug_errors = os.getenv("DEBUG_ERRORS", "0") == "1"
            if debug_errors:
                return {"error": f"Google AI error: {str(e)}"}, 500
            # If we can't reach Gemini and have no local answer, keep the UX smooth by returning
            # a helpful message instead of a hard 500.
            return {
                "response": "I’m having trouble connecting to Google AI right now, so I can only answer from my local knowledge base.\n\nTry asking about:\n- admissions process\n- fees\n- required documents\n- scholarships\n- college timings\n- contact information",
                "analytics": {"latency": "fallback", "tokens_saved": "N/A (Local KB)"},
            }, 200



# --- Routes ---
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/knowledge')
def get_knowledge():
    """Returns the full knowledge base for the frontend dashboard."""
    try:
        json_path = os.path.join(os.path.dirname(__file__), 'knowledge_base.json')
        if os.path.exists(json_path):
            with open(json_path, 'r') as f:
                return jsonify(json.load(f)), 200
        return jsonify({"error": "Knowledge base not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/chat', methods=['POST'])
@limiter.limit(Config.RATE_LIMIT)
def chat():
    data = request.json or {}
    user_message = data.get('message', '').strip()
    session_id = data.get('session_id', 'default')
    
    if not user_message:
        return jsonify({"error": "Empty message"}), 400
    if len(user_message) > Config.MAX_MESSAGE_LENGTH:
        return jsonify({"error": f"Message too long (max {Config.MAX_MESSAGE_LENGTH} characters)."}), 413

    # Session Handling
    if session_id not in sessions:
        sessions[session_id] = []
    
    # Add User Message
    sessions[session_id].append({"role": "user", "content": user_message})
    sessions[session_id] = sessions[session_id][-6:] # Keep context short
    
    # Get Response
    result, status_code = AIService.get_chat_response(sessions[session_id])
    
    if status_code == 200:
        sessions[session_id].append({"role": "assistant", "content": result['response']})

    return jsonify(result), status_code

@app.route('/health')
def health_check():
    return jsonify({"status": "healthy", "time": time.time()})

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(429)
def ratelimit_handler(e):
    return jsonify({"error": f"Rate limit exceeded: {e.description}"}), 429

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    logger.info(f"🛡️ UniBot (Google Gemini) Live on Port {Config.PORT}")
    app.run(debug=True, host='0.0.0.0', port=Config.PORT)
