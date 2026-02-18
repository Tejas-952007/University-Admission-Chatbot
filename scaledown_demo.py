#!/usr/bin/env python3
"""
=============================================================================
  ScaleDown AI — Demo Script
  University Admission Chatbot Integration
=============================================================================

  What is ScaleDown AI?
  ─────────────────────
  ScaleDown AI is a service that "compresses" large blocks of text before
  you send them to an AI model like Gemini or GPT-4.

  Why do we need this?
  ─────────────────────
  AI models charge you based on how many "tokens" (roughly words) you send.
  Our knowledge base has 40+ topics — but if a student asks about fees,
  they don't need us to send Gemini the content about sports, clubs, or
  ragging policy. ScaleDown reads the student's question and removes all
  the irrelevant parts, keeping only what matters.

  Result: Fewer tokens sent → Lower cost → Faster responses.

  Real example from this project:
  ─────────────────────────────────
  Student asks: "What is the hostel fee?"
  Before ScaleDown: 500 tokens (entire knowledge base)
  After ScaleDown:  ~50 tokens (only hostel-related content)
  Savings: 90% fewer tokens!

  This script runs 5 demos showing different ways to use ScaleDown:
    Demo 1 — Basic REST API call (the simplest way)
    Demo 2 — Full workflow: Compress → Send to Gemini → Get answer
    Demo 3 — RAG without a vector database
    Demo 4 — Using the ScaleDown Python SDK
    Demo 5 — How ScaleDown is integrated in our chatbot (app.py)

  Supported AI Models (for ScaleDown's token counting):
    Gemini: gemini-2.5-flash | gemini-2.5-pro | gemini-2.5-flash-lite | gemini-2.0-flash
    OpenAI: gpt-4o | gpt-4o-mini

  API Docs: https://docs.scaledown.ai
  API URL:  https://api.scaledown.xyz/compress/raw/
=============================================================================
"""

import os
import json
import time
import requests
from dotenv import load_dotenv


# =============================================================================
#   Load API Keys from .env file
#   These are secret keys — never share them publicly or commit them to Git.
# =============================================================================

load_dotenv(override=True)

SCALEDOWN_API_KEY = os.getenv("SCALEDOWN_API_KEY", "")
SCALEDOWN_API_URL = os.getenv("SCALEDOWN_API_URL", "https://api.scaledown.xyz")
GEMINI_API_KEY    = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY", "")

# The full URL for the ScaleDown compression endpoint
SCALEDOWN_ENDPOINT = f"{SCALEDOWN_API_URL.rstrip('/')}/compress/raw/"

# Every request to ScaleDown needs these headers (authentication + content type)
SCALEDOWN_HEADERS = {
    "x-api-key":    SCALEDOWN_API_KEY,
    "Content-Type": "application/json",
}


# =============================================================================
#   Terminal Color Helpers
#   These make the demo output easier to read in the terminal.
#   (They're just ANSI escape codes — standard terminal coloring.)
# =============================================================================

GREEN  = "\033[92m"   # Success messages
YELLOW = "\033[93m"   # Warnings
CYAN   = "\033[96m"   # Info / highlights
RED    = "\033[91m"   # Errors
BOLD   = "\033[1m"    # Bold text
RESET  = "\033[0m"    # Reset to default


def print_banner(title: str) -> None:
    """Print a section header banner in the terminal."""
    print(f"\n{BOLD}{CYAN}{'=' * 60}{RESET}")
    print(f"{BOLD}{CYAN}  {title}{RESET}")
    print(f"{BOLD}{CYAN}{'=' * 60}{RESET}\n")


def print_success(message: str) -> None:
    print(f"{GREEN}✅ {message}{RESET}")


def print_warning(message: str) -> None:
    print(f"{YELLOW}⚠️  {message}{RESET}")


def print_error(message: str) -> None:
    print(f"{RED}❌ {message}{RESET}")


def print_info(message: str) -> None:
    print(f"   {message}")


# =============================================================================
#   Core Helper: Call the ScaleDown API
#
#   This function is the heart of the demo. It sends text to ScaleDown
#   and gets back a compressed version that's relevant to the user's question.
# =============================================================================

def compress_with_scaledown(
    context:  str,
    prompt:   str,
    model:    str   = "gemini-2.5-flash",
    rate:     str   = "auto",
    timeout:  float = 15.0,
) -> dict | None:
    """
    Compress a large block of text using the ScaleDown AI API.

    How it works:
    1. You provide a large "context" (e.g., a knowledge base or document)
    2. You provide the user's "prompt" (their question)
    3. ScaleDown reads both and removes parts of the context that are NOT
       relevant to the question
    4. You get back a much shorter version of the context

    Parameters:
        context  : The large text you want to compress
                   (e.g., a knowledge base, a PDF, a long document)
        prompt   : The user's question — ScaleDown uses this to decide what to keep
        model    : Which AI model you'll send the result to (for accurate token counting)
                   Options: gemini-2.5-flash, gemini-2.5-pro, gpt-4o, gpt-4o-mini, etc.
        rate     : How aggressively to compress
                   "auto" = ScaleDown decides (recommended)
                   0.5    = Keep 50% of the original
                   0.3    = Keep only 30% (very aggressive)
        timeout  : How long to wait for the API response (in seconds)

    Returns:
        A dictionary with:
            compressed_prompt        — The compressed text (send this to your LLM)
            original_prompt_tokens   — Token count BEFORE compression
            compressed_prompt_tokens — Token count AFTER compression
            compression_ratio        — e.g. 0.27 means 27% of original size
            latency_ms               — How long ScaleDown took to process
            model_used               — Which model was used for tokenization
        Or None if compression failed (e.g., no API key, network error).
    """
    if not SCALEDOWN_API_KEY:
        print_warning("SCALEDOWN_API_KEY is not set in .env — skipping compression.")
        return None

    # Build the request body according to ScaleDown's API specification
    request_body = {
        "context":   context,           # The large text to compress
        "prompt":    prompt,            # The user's question (guides what to keep)
        "model":     model,             # Target LLM (for token counting accuracy)
        "scaledown": {"rate": rate},    # Compression aggressiveness
    }

    try:
        response = requests.post(
            SCALEDOWN_ENDPOINT,
            headers=SCALEDOWN_HEADERS,
            json=request_body,
            timeout=timeout,
        )
        response.raise_for_status()  # Raise an error if HTTP status is 4xx or 5xx
        api_data = response.json()

        # ── Parse the API Response ────────────────────────────────────────────
        # ScaleDown wraps the main data inside a "results" key:
        # {
        #   "results": {
        #     "compressed_prompt": "...",
        #     "original_prompt_tokens": 500,
        #     "compressed_prompt_tokens": 120,
        #     "compression_ratio": 0.24
        #   },
        #   "latency_ms": 73,
        #   "model_used": "gemini-2.5-flash",
        #   "total_original_tokens": 500,
        #   "total_compressed_tokens": 120
        # }
        # We flatten this into a clean, consistent dictionary for easy use.
        inner = api_data.get("results", {})

        result = {
            "compressed_prompt":        inner.get("compressed_prompt"),
            "original_prompt_tokens":   inner.get("original_prompt_tokens",
                                            api_data.get("total_original_tokens")),
            "compressed_prompt_tokens": inner.get("compressed_prompt_tokens",
                                            api_data.get("total_compressed_tokens")),
            "compression_ratio":        inner.get("compression_ratio",
                                            api_data.get("request_metadata", {}).get("average_compression_ratio")),
            "successful":               inner.get("success", api_data.get("successful", False)),
            "latency_ms":               api_data.get("latency_ms"),
            "model_used":               api_data.get("model_used"),
            "request_metadata":         api_data.get("request_metadata", {}),
            "_raw":                     api_data,   # Keep raw response for debugging
        }

        if result["compressed_prompt"]:
            return result

        print_warning(f"ScaleDown returned no compressed text. Raw response: {api_data}")

    except requests.exceptions.HTTPError as error:
        print_error(f"HTTP {error.response.status_code}: {error.response.text[:200]}")
    except Exception as error:
        print_error(f"ScaleDown request failed: {error}")

    return None


def display_compression_stats(result: dict) -> None:
    """
    Print a human-readable summary of the compression results.

    Shows:
    - How many tokens before and after compression
    - What percentage was saved
    - How long ScaleDown took
    - Which model was used
    """
    original_tokens   = result.get("original_prompt_tokens",   "?")
    compressed_tokens = result.get("compressed_prompt_tokens", "?")
    latency           = result.get("latency_ms",               "?")
    ratio             = result.get("compression_ratio")
    model             = result.get("model_used",               "?")
    metadata          = result.get("request_metadata",         {})
    compression_rate  = metadata.get("compression_rate",       "auto")

    # Calculate percentage saved
    savings_text = ""
    if isinstance(original_tokens, (int, float)) and isinstance(compressed_tokens, (int, float)) and original_tokens > 0:
        percent_saved = int((1 - compressed_tokens / original_tokens) * 100)
        savings_text = f"  ({percent_saved}% saved)"
    elif isinstance(ratio, float):
        percent_saved = int((1 - ratio) * 100)
        savings_text = f"  ({percent_saved}% saved)"

    print_info(f"Original tokens  : {BOLD}{original_tokens}{RESET}")
    print_info(f"Compressed tokens: {BOLD}{compressed_tokens}{RESET}{GREEN}{savings_text}{RESET}")
    print_info(f"Compression ratio: {f'{ratio:.3f}' if isinstance(ratio, float) else ratio}")
    print_info(f"Compression rate : {compression_rate}")
    print_info(f"Model used       : {model}")
    print_info(f"ScaleDown latency: {latency} ms")


# =============================================================================
#   DEMO 1 — Basic REST API (Quickstart)
#
#   The simplest way to use ScaleDown: just make a POST request.
#   This demo shows the 3 steps from the ScaleDown documentation.
# =============================================================================

def demo_1_quickstart() -> None:
    print_banner("DEMO 1 — Quickstart: Basic REST API Compression")

    print(f"{BOLD}Step 1: Set up the connection{RESET}")
    print_info(f"API Endpoint : {SCALEDOWN_ENDPOINT}")
    print_info(f"API Key      : {'SET ✅' if SCALEDOWN_API_KEY else 'MISSING ❌'}")

    print(f"\n{BOLD}Step 2: Prepare the text to compress{RESET}")

    # This is a sample knowledge base excerpt about TVIT
    context_to_compress = (
        "TechVision Institute of Technology (TVIT) was established in 2005. "
        "It offers B.Tech programs in Computer Science, Electronics, Mechanical, "
        "Civil, and Information Technology. The annual tuition fee is ₹1,20,000. "
        "Admission is based on JEE Main scores. The minimum cutoff is 60 percentile. "
        "The campus spans 50 acres with state-of-the-art labs, a library with 50,000+ "
        "books, sports facilities, and a 500-seat auditorium. Hostel accommodation is "
        "available for both boys and girls. The placement rate is 92% with top recruiters "
        "like Google, Microsoft, Infosys, TCS, and Wipro. Average package is ₹8.5 LPA. "
        "The college has NAAC A+ accreditation and NBA approval for all programs."
    )
    user_question = "What is the annual tuition fee and placement rate at TVIT?"

    print_info(f"Context length : {len(context_to_compress)} characters")
    print_info(f"User question  : {user_question}")
    print_info(f"Target model   : gemini-2.5-flash")
    print_info(f"Compression    : auto (ScaleDown decides)")

    print(f"\n{BOLD}Step 3: Call the ScaleDown API{RESET}")
    result = compress_with_scaledown(context_to_compress, user_question, model="gemini-2.5-flash")

    if result:
        print_success("Compression successful!")
        display_compression_stats(result)

        print(f"\n{BOLD}Compressed text (what gets sent to Gemini):{RESET}")
        print(f"{CYAN}{result['compressed_prompt'][:300]}...{RESET}")

        print(f"\n{BOLD}Full API response structure:{RESET}")
        # Show everything except the compressed text (already shown above) and raw response
        display_data = {k: v for k, v in result.items() if k not in ("compressed_prompt", "_raw")}
        print(json.dumps(display_data, indent=2))
    else:
        print_warning("Compression skipped (API key missing or network error).")
        print_info("Here's what a successful response looks like:")
        print(json.dumps({
            "compressed_prompt":        "The annual tuition fee is ₹1,20,000. Placement rate is 92%.",
            "original_prompt_tokens":   150,
            "compressed_prompt_tokens": 30,
            "compression_ratio":        0.20,
            "successful":               True,
            "latency_ms":               73,
        }, indent=2))


# =============================================================================
#   DEMO 2 — Full Workflow: Compress → Send to Gemini
#
#   This shows the complete pipeline:
#   1. Take a long context (e.g., a Wikipedia article)
#   2. Compress it with ScaleDown (keeping only what's relevant to the question)
#   3. Send the compressed context + question to Gemini
#   4. Get a concise, accurate answer
#
#   This is exactly how our chatbot works internally!
# =============================================================================

def demo_2_compress_then_gemini() -> None:
    print_banner("DEMO 2 — Full Workflow: Compress → Send to Gemini")

    # A long context (like a Wikipedia article or a document)
    long_context = (
        "Lionel Messi is an Argentine professional footballer who plays as a forward "
        "for Inter Miami CF and the Argentina national team. Widely regarded as one of "
        "the greatest players of all time, Messi has won a record eight Ballon d'Or awards "
        "and a record six European Golden Shoes. He has spent most of his career at "
        "Barcelona, where he won ten La Liga titles, seven Copa del Rey titles, and four "
        "UEFA Champions League titles. In 2021, he joined Paris Saint-Germain and in 2023 "
        "he moved to Inter Miami. He won the 2022 FIFA World Cup with Argentina."
    )
    user_question = "How many Ballon d'Or awards does Messi have?"

    print(f"{BOLD}Long context (we want to compress this):{RESET}")
    print_info(long_context[:120] + "...")
    print(f"\n{BOLD}User's question:{RESET}")
    print_info(user_question)

    # ── Step 1: Compress the context ─────────────────────────────────────────
    print(f"\n{BOLD}Step 1: Compress the context with ScaleDown{RESET}")
    print_info("ScaleDown will remove everything not relevant to the Ballon d'Or question...")

    result = compress_with_scaledown(
        context=long_context,
        prompt=user_question,
        model="gemini-2.5-flash",
        rate="auto",
    )

    if result:
        compressed_context = result["compressed_prompt"]
        print_success("Context compressed!")
        display_compression_stats(result)
    else:
        print_warning("ScaleDown not available — using the full context.")
        compressed_context = long_context

    # ── Step 2: Build the prompt for Gemini ──────────────────────────────────
    print(f"\n{BOLD}Step 2: Build the prompt for Gemini{RESET}")
    final_prompt = (
        f"System: You are a helpful assistant. Answer using only the provided context.\n\n"
        f"Context: {compressed_context}\n\n"
        f"User: {user_question}"
    )
    print_info(f"Final prompt length: {len(final_prompt)} characters")

    # ── Step 3: Send to Gemini ────────────────────────────────────────────────
    print(f"\n{BOLD}Step 3: Send to Gemini and get the answer{RESET}")

    if GEMINI_API_KEY:
        try:
            from google import genai
            gemini_client = genai.Client(api_key=GEMINI_API_KEY)

            start_time = time.time()
            response   = gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=final_prompt,
            )
            latency_ms = (time.time() - start_time) * 1000

            print_success(f"Gemini responded in {latency_ms:.0f}ms")
            print(f"\n{BOLD}Gemini's Answer:{RESET}")
            print(f"{GREEN}{response.text}{RESET}")

        except Exception as error:
            print_error(f"Gemini call failed: {error}")
    else:
        print_warning("GEMINI_API_KEY not set — skipping Gemini call.")
        print_info("The compressed context would be sent to Gemini like this:")
        print(f"{CYAN}{final_prompt[:400]}...{RESET}")


# =============================================================================
#   DEMO 3 — RAG Without a Vector Database
#
#   RAG = Retrieval-Augmented Generation
#
#   Traditional RAG requires:
#   - A vector database (like ChromaDB, Pinecone, Weaviate)
#   - Embedding models to convert text to vectors
#   - Complex similarity search infrastructure
#
#   ScaleDown RAG requires:
#   - Just the ScaleDown API!
#
#   Instead of building a vector index, you just dump your entire knowledge
#   base into ScaleDown along with the user's question. ScaleDown figures out
#   which parts are relevant and removes the rest.
#
#   This is perfect for small-to-medium knowledge bases (up to ~100 pages).
# =============================================================================

def demo_3_rag_without_vector_db() -> None:
    print_banner("DEMO 3 — RAG Without a Vector Database")

    # Load our chatbot's actual knowledge base
    kb_file_path = os.path.join(os.path.dirname(__file__), "knowledge_base.json")

    if os.path.exists(kb_file_path):
        with open(kb_file_path, "r") as f:
            kb_data = json.load(f)

        # Convert the first 10 intents into a readable text format
        knowledge_text = ""
        for intent in kb_data.get("intents", [])[:10]:
            tag = intent.get("tag", "")
            for response in intent.get("responses", [])[:1]:  # Just the first response
                knowledge_text += f"\n## {tag}\n{response}\n"

        print_info(f"Loaded {len(kb_data.get('intents', []))} intents from knowledge_base.json")
    else:
        # Fallback: use a hardcoded sample knowledge base
        knowledge_text = """
## Fees
Annual tuition fee is ₹1,20,000. Hostel fee is ₹60,000/year.
Scholarships are available for merit students (top 10%) — up to 50% fee waiver.

## Placement
92% placement rate. Average package ₹8.5 LPA. Top recruiters: Google, Microsoft, TCS.

## Contact
Email: admissions@tvit.edu.in | Phone: +91-9876543210 | Office hours: 9 AM – 5 PM Mon–Sat
"""
        print_warning("knowledge_base.json not found — using sample data.")

    user_question = "What are the fees and scholarship options?"

    print(f"{BOLD}Knowledge base size:{RESET} {len(knowledge_text)} characters")
    print(f"{BOLD}User question:{RESET} {user_question}\n")

    # ── ScaleDown compresses the KB to only what's relevant ──────────────────
    print(f"{BOLD}ScaleDown will compress the knowledge base to only fee/scholarship content:{RESET}")

    result = compress_with_scaledown(
        context=knowledge_text,
        prompt=user_question,
        model="gemini-2.5-flash",
        rate="auto",
    )

    if result:
        compressed_context = result["compressed_prompt"]
        print_success("Knowledge base compressed!")
        display_compression_stats(result)
    else:
        print_warning("ScaleDown not available — using full knowledge base.")
        compressed_context = knowledge_text

    # ── Send compressed context to Gemini ────────────────────────────────────
    print(f"\n{BOLD}Sending compressed context to Gemini for the final answer:{RESET}")

    if GEMINI_API_KEY:
        try:
            from google import genai
            gemini_client = genai.Client(api_key=GEMINI_API_KEY)

            rag_prompt = (
                f"You are the Official Admission Assistant for TechVision Institute of Technology.\n"
                f"Answer the student's question using ONLY the provided context.\n\n"
                f"Context:\n{compressed_context}\n\n"
                f"Student Question: {user_question}\n\n"
                f"Answer concisely and helpfully:"
            )

            start_time = time.time()
            response   = gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=rag_prompt,
            )
            latency_ms = (time.time() - start_time) * 1000

            print_success(f"Gemini RAG response in {latency_ms:.0f}ms")
            print(f"\n{BOLD}RAG Answer:{RESET}")
            print(f"{GREEN}{response.text}{RESET}")

        except Exception as error:
            print_error(f"Gemini call failed: {error}")
    else:
        print_warning("GEMINI_API_KEY not set — showing compressed context only.")
        print(f"\n{BOLD}Compressed context (ready to send to any LLM):{RESET}")
        print(f"{CYAN}{compressed_context[:500]}{RESET}")


# =============================================================================
#   DEMO 4 — Python SDK
#
#   ScaleDown also provides an official Python package (pip install scaledown)
#   that wraps the REST API in a clean Python class.
#
#   Advantages of the SDK over raw REST:
#   - Cleaner code (no manual HTTP requests)
#   - Built-in error handling
#   - Batch compression (compress multiple docs at once)
#   - result.content, result.savings_percent — easy to use
# =============================================================================

def demo_4_python_sdk() -> None:
    print_banner("DEMO 4 — Python SDK: ScaleDownCompressor")

    try:
        from scaledown.compressor import ScaleDownCompressor
        from scaledown.exceptions import ScaleDownError, AuthenticationError, APIError
    except ImportError:
        # SDK not installed — show the code they would write if it were installed
        print_warning("The 'scaledown' Python package is not installed.")
        print_info("Install it with:  pip install scaledown")
        print_info("Or with extras:   pip install \"scaledown[haste,semantic]\"")
        print_info("\nHere's how you would use it once installed:\n")
        print(f"""{CYAN}
from scaledown.compressor import ScaleDownCompressor
import scaledown

# Option A: Set your API key globally (applies to all compressors)
scaledown.set_api_key("your-scaledown-api-key")

# Option B: Pass the API key directly to the compressor
compressor = ScaleDownCompressor(
    target_model="gemini-2.5-flash",  # Which LLM you'll send the result to
    rate=0.5,                          # Keep 50% of the original text (or use "auto")
    api_key="your-scaledown-api-key",
)

# Compress a single document
result = compressor.compress(
    context="Long university admission document with many topics...",
    prompt="What are the eligibility criteria for B.Tech admission?",
)
print(result.content)           # The compressed text
print(result.savings_percent)   # e.g. 48.3 (means 48.3% tokens saved)

# Compress multiple documents at once (batch mode)
results = compressor.compress(
    context=["Document A text here", "Document B text here"],
    prompt=["Question about A",      "Question about B"],
)
for r in results:
    print(r.content, r.savings_percent)
{RESET}""")
        return

    # SDK is installed — run the actual demo
    if not SCALEDOWN_API_KEY:
        print_warning("SCALEDOWN_API_KEY not set in .env — cannot run SDK demo.")
        return

    try:
        import scaledown
        scaledown.set_api_key(SCALEDOWN_API_KEY)

        compressor = ScaleDownCompressor(
            target_model="gemini-2.5-flash",
            rate="auto",
        )

        context = (
            "TVIT offers B.Tech in CS, ECE, ME, CE, IT. "
            "Fees: ₹1,20,000/year. Hostel: ₹60,000/year. "
            "Admission via JEE Main (60 percentile cutoff). "
            "Scholarships: merit-based up to 50% waiver. "
            "Placements: 92% rate, ₹8.5 LPA avg, Google/Microsoft/TCS recruit."
        )
        prompt = "What is the hostel fee?"

        print(f"{BOLD}Compressing via Python SDK...{RESET}")
        result = compressor.compress(context=context, prompt=prompt)

        print_success("SDK compression successful!")
        print_info(f"Compressed text : {result.content}")
        print_info(f"Tokens saved    : {result.savings_percent:.1f}%")

    except AuthenticationError:
        print_error("Invalid ScaleDown API key. Check your SCALEDOWN_API_KEY in .env")
    except APIError as error:
        print_error(f"ScaleDown API error: {error}")
    except ScaleDownError as error:
        print_error(f"ScaleDown error: {error}")
    except Exception as error:
        print_error(f"Unexpected error: {error}")


# =============================================================================
#   DEMO 5 — How ScaleDown is Integrated in Our Chatbot (app.py)
#
#   This demo doesn't call any APIs — it just explains the architecture
#   and shows the current configuration from your .env file.
# =============================================================================

def demo_5_chatbot_integration_summary() -> None:
    print_banner("DEMO 5 — Chatbot Integration Summary")

    print(f"""{BOLD}How ScaleDown fits into the chatbot pipeline (app.py):{RESET}

{CYAN}The full flow when a student sends a message:{RESET}

  Student types: "What is the hostel fee?"
       │
       ▼
  {BOLD}[1] Local Knowledge Base Search{RESET}
       │   Fast keyword/fuzzy matching against knowledge_base.json
       │   If score ≥ 4.0 → answer instantly (no API calls needed!)
       │
       ▼ (if no confident local match)
  {BOLD}[2] Filter Knowledge Base{RESET}
       │   Remove intents not related to the question
       │   e.g., remove: courses, clubs, sports, ragging, etc.
       │   Keep: hostel, fees, facilities
       │
       ▼
  {BOLD}[3] ScaleDown Compression{RESET}
       │   Further reduce tokens at the word/sentence level
       │   Typical savings: 40–70% fewer tokens
       │
       ▼
  {BOLD}[4] Gemini AI Call{RESET}
       │   Send compressed context + question to Gemini
       │   Gemini generates a natural, friendly answer
       │
       ▼
  {BOLD}[5] Response to Student{RESET}
       Answer displayed in the chat interface

{CYAN}Where to find each step in app.py:{RESET}
  Step 1 → find_best_kb_match()
  Step 2 → filter_knowledge_base_by_query()
  Step 3 → compress_context_with_scaledown()
  Step 4 → AIService.get_response()
  Step 5 → /chat endpoint (Flask route)

{CYAN}ScaleDown configuration (from .env):{RESET}
  SCALEDOWN_API_KEY   = Your ScaleDown API key
  SCALEDOWN_API_URL   = https://api.scaledown.xyz (don't change)
  SCALEDOWN_RATE      = "auto" (recommended) or 0.0–1.0
  SCALEDOWN_MODEL     = gemini-2.5-flash (target LLM for token counting)
  SCALEDOWN_TIMEOUT_SECONDS = 10 (give up after 10 seconds)
  SCALEDOWN_BACKOFF_SECONDS = 60 (pause ScaleDown for 60s after failure)

{CYAN}Supported models for SCALEDOWN_MODEL:{RESET}
  Gemini: gemini-2.5-flash | gemini-2.5-pro | gemini-2.5-flash-lite | gemini-2.0-flash
  OpenAI: gpt-4o | gpt-4o-mini
""")

    # Show current configuration status
    print(f"{BOLD}Your current .env configuration:{RESET}")

    config_items = [
        ("SCALEDOWN_API_KEY",        SCALEDOWN_API_KEY[:8] + "..." if SCALEDOWN_API_KEY else "NOT SET ❌"),
        ("SCALEDOWN_API_URL",        SCALEDOWN_API_URL),
        ("SCALEDOWN_RATE",           os.getenv("SCALEDOWN_RATE", "auto")),
        ("SCALEDOWN_MODEL",          os.getenv("SCALEDOWN_MODEL", "(not set)")),
        ("GEMINI_API_KEY",           "SET ✅" if GEMINI_API_KEY else "NOT SET ❌"),
        ("GEMINI_MODEL",             os.getenv("GEMINI_MODEL", "gemini-2.5-flash")),
        ("OPENAI_API_KEY",           "SET ✅" if OPENAI_API_KEY else "NOT SET (optional)"),
    ]

    for key, value in config_items:
        # Color the value green if it's set, red if it's missing
        color = GREEN if ("SET ✅" in str(value) or ("NOT SET" not in str(value) and value)) else RED
        print(f"   {color}{key:<30}{RESET} = {value}")


# =============================================================================
#   MAIN — Demo Menu
#   Run this script with: python scaledown_demo.py
# =============================================================================

def main() -> None:
    print(f"""
{BOLD}{CYAN}╔══════════════════════════════════════════════════════════╗
║       ScaleDown AI — University Admission Chatbot        ║
║              Complete Integration Demo                   ║
╚══════════════════════════════════════════════════════════╝{RESET}

  Docs : https://docs.scaledown.ai
  API  : https://api.scaledown.xyz/compress/raw/
""")

    # List of available demos
    demos = [
        ("1", "Quickstart — Basic REST API",             demo_1_quickstart),
        ("2", "Workflow  — Compress → Gemini",           demo_2_compress_then_gemini),
        ("3", "RAG       — No Vector DB needed",         demo_3_rag_without_vector_db),
        ("4", "Python SDK — ScaleDownCompressor class",  demo_4_python_sdk),
        ("5", "Chatbot Integration Summary",             demo_5_chatbot_integration_summary),
        ("0", "Run ALL demos",                           None),
    ]

    print(f"{BOLD}Select a demo to run:{RESET}")
    for number, label, _ in demos:
        print(f"  [{number}] {label}")

    choice = input(f"\n{BOLD}Enter your choice (default = 0 for all): {RESET}").strip() or "0"

    if choice == "0":
        # Run all demos in order
        for number, label, demo_function in demos:
            if demo_function:
                demo_function()
    else:
        # Run the selected demo
        for number, label, demo_function in demos:
            if choice == number and demo_function:
                demo_function()
                break
        else:
            print_error(f"Invalid choice: '{choice}'. Please enter a number from 0 to 5.")

    print(f"\n{BOLD}{GREEN}Demo complete! 🎉{RESET}")
    print(f"Start the chatbot with: {CYAN}python app.py{RESET}\n")


if __name__ == "__main__":
    main()
