# ==========================================
#  College Admission Chatbot Backend
#  Created by: Tejas
#  Description: A Flask-based AI chatbot for handling college admission queries
#  using Google Gemini and a local Vector Database (ChromaDB).
# ==========================================

import os
import logging
import time
import json
import requests
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import torch

# --- Configuration & Logging ---
load_dotenv(override=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("UniBot-Backend")

class Config:
    PORT = int(os.getenv("PORT", 5000))
    # Aapki provided Google API Key
    GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
    if not GOOGLE_API_KEY:
        raise ValueError("Missing GEMINI_API_KEY in environment variables!")
    MAX_MESSAGE_LENGTH = 500
    RATE_LIMIT = "20 per minute"
    
    # ScaleDown settings
    SCALEDOWN_API_KEY = os.getenv("SCALEDOWN_API_KEY", "")
    SCALEDOWN_API_URL = os.getenv("SCALEDOWN_API_URL", "https://api.scaledown.xyz")
    SCALEDOWN_RATE = os.getenv("SCALEDOWN_RATE", "auto")
    SCALEDOWN_MODEL = os.getenv("SCALEDOWN_MODEL", "gemini-2.0-flash")
    SCALEDOWN_TIMEOUT = int(os.getenv("SCALEDOWN_TIMEOUT_SECONDS", 10))
    SCALEDOWN_BACKOFF = int(os.getenv("SCALEDOWN_BACKOFF_SECONDS", 60))
    
    # Local KB settings
    LOCAL_KB_FIRST = bool(int(os.getenv("LOCAL_KB_FIRST", 1)))
    LOCAL_KB_MIN_SCORE = float(os.getenv("LOCAL_KB_MIN_SCORE", 4.0))
    LOCAL_KB_MATCH_MIN_SCORE = float(os.getenv("LOCAL_KB_MATCH_MIN_SCORE", 2.0))
    LOCAL_KB_DEBUG = bool(int(os.getenv("LOCAL_KB_DEBUG", 0)))

# --- App Setup ---
app = Flask(__name__)
CORS(app)
limiter = Limiter(get_remote_address, app=app, storage_uri="memory://")

# --- Vector Store Setup ---
try:
    # Initialize ChromaDB client
    client = chromadb.PersistentClient(path="./chroma_db")
    
    # Create collection for knowledge base
    collection = client.get_or_create_collection(
        name="knowledge_base",
        metadata={"hnsw:space": "cosine"}  # Cosine similarity for embeddings
    )
    
    # Load sentence transformer model
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    logger.info("✅ ChromaDB Vector Store Initialized Successfully")
except Exception as e:
    logger.error(f"❌ Vector Store Setup Failed: {e}")
    embedding_model = None
    collection = None

# --- Knowledge Base Processing ---
def initialize_vector_store():
    """Initialize the vector store with knowledge_base.json content"""
    try:
        with open('knowledge_base.json', 'r') as f:
            kb_data = json.load(f)
        
        # Clear existing collection
        try:
            client.delete_collection("knowledge_base")
        except:
            pass  # Collection might not exist yet
        
        # Recreate collection
        collection = client.get_or_create_collection(
            name="knowledge_base",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Process intents and store in vector store
        documents = []
        metadatas = []
        ids = []
        
        for idx, intent in enumerate(kb_data.get('intents', [])):
            # Combine patterns and responses for rich context
            combined_text = " ".join(intent.get('patterns', [])) + " " + " ".join(intent.get('responses', []))
            
            documents.append(combined_text)
            metadatas.append({
                "tag": intent.get('tag', 'unknown'),
                "patterns": json.dumps(intent.get('patterns', [])),
                "responses": json.dumps(intent.get('responses', [])),
                "context_set": intent.get('context_set', '')
            })
            ids.append(f"intent_{idx}")
        
        # Generate embeddings
        embeddings = embedding_model.encode(documents).tolist()
        
        # Add to collection
        collection.add(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"✅ Vector Store Initialized with {len(documents)} intents")
        return collection
    except Exception as e:
        logger.error(f"❌ Vector Store Initialization Failed: {e}")
        return None

# Initialize vector store on startup
vector_collection = initialize_vector_store()

def query_vector_store(query, top_k=3):
    """Query the vector store for relevant intents"""
    if not embedding_model or not vector_collection:
        return []
    
    try:
        # Encode query
        query_embedding = embedding_model.encode([query]).tolist()
        
        # Query collection
        results = vector_collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results['ids'][0])):
            intent_data = {
                "tag": results['metadatas'][0][i]['tag'],
                "patterns": json.loads(results['metadatas'][0][i]['patterns']),
                "responses": json.loads(results['metadatas'][0][i]['responses']),
                "distance": results['distances'][0][i],
                "similarity_score": 1 - results['distances'][0][i]  # Convert distance to similarity
            }
            formatted_results.append(intent_data)
        
        if Config.LOCAL_KB_DEBUG:
            logger.info(f"Vector Query Results: {formatted_results}")
        
        return formatted_results
    except Exception as e:
        logger.error(f"❌ Vector Query Failed: {e}")
        return []

def get_system_context(user_message=""):
    """Get system context with local KB matching if enabled"""
    stats = {"full_count": 0, "compressed_count": 0}
    
    try:
        # Try local KB matching first if enabled
        if Config.LOCAL_KB_FIRST and vector_collection:
            local_matches = query_vector_store(user_message, top_k=5)
            
            # Filter by similarity threshold
            relevant_intents = [
                intent for intent in local_matches
                if intent['similarity_score'] >= Config.LOCAL_KB_MIN_SCORE
            ]
            
            if relevant_intents:
                # Format as knowledge base structure
                kb_data = {"intents": relevant_intents}
                stats['full_count'] = len(local_matches)
                stats['compressed_count'] = len(relevant_intents)
                
                data_str = json.dumps(kb_data, indent=2)
            else:
                # Fallback to full knowledge base if no good matches
                with open('knowledge_base.json', 'r') as f:
                    kb_data = json.load(f)
                stats['full_count'] = len(kb_data.get('intents', []))
                stats['compressed_count'] = stats['full_count']
                data_str = json.dumps(kb_data, indent=2)
        else:
            # Use full knowledge base
            with open('knowledge_base.json', 'r') as f:
                kb_data = json.load(f)
            stats['full_count'] = len(kb_data.get('intents', []))
            stats['compressed_count'] = stats['full_count']
            data_str = json.dumps(kb_data, indent=2)
    except Exception as e:
        logger.error(f"Error loading knowledge base: {e}")
        data_str = "Error loading data."

    prompt = f"""
    You are TVIT Admission Assistant, the official AI for TechVision Institute of Technology (TVIT).
    Your goal is to help students and parents with their queries professionally and warmly.

    ### RULES
    1. ONLY answer admission-related questions based on the provided Context.
    2. If the answer is not in the context, say "I don't have this information in my database."
    3. Suggest contacting the admission office for complex cases.
    4. Format lists nicely as Markdown.
    5. Convert any HTML (like <br>) in the context to Markdown.
    6. **LANGUAGE**: Always answer in the SAME LANGUAGE as the User's Query. Translate the context if necessary. (e.g. Marathi query -> Marathi response).
    7. **COMPLEX QUERIES**: If the user asks multiple questions (e.g. "about internship AND faculty"), answer BOTH parts clearly. Synthesize information from different context sections.
    
    ### CONTEXT (Retrieved from Knowledge Base)
    {data_str}
    """
    return prompt, stats

# --- API Service Layer ---
from functools import lru_cache
import hashlib

# Simple in-memory cache
class ResponseCache:
    _cache = {}
    
    @staticmethod
    def get(key):
        return ResponseCache._cache.get(key)
        
    @staticmethod
    def set(key, value):
        # Limit cache size to 1000 items
        if len(ResponseCache._cache) > 1000:
            ResponseCache._cache.pop(next(iter(ResponseCache._cache)))
        ResponseCache._cache[key] = value

class AIService:
    @staticmethod
    def get_chat_response(history):
        try:
            latest_user_msg = history[-1]['content'] if history else ""
            
            # Check Cache
            query_hash = hashlib.md5(latest_user_msg.lower().encode()).hexdigest()
            cached = ResponseCache.get(query_hash)
            if cached:
                return {
                    "response": cached,
                    "analytics": {
                        "latency": "0ms (Cached)",
                        "tokens_saved": "100%"
                    }
                }, 200

            # 1. System Instruction Load karein
            # ... existing logic ...
            latest_user_msg = history[-1]['content'] if history else ""
            system_instruction, stats = get_system_context(latest_user_msg)
            
            # Estimate tokens: ~50 tokens per intent block on average
            intents_removed = stats['full_count'] - stats['compressed_count']
            est_tokens_saved = intents_removed * 50 
            
            # Calculate Percentage (e.g. 80% Compressed)
            compression_pct = 0
            if stats['full_count'] > 0:
                compression_pct = int((intents_removed / stats['full_count']) * 100)

            # 2. Last user message + System Context combine karein
            last_message = history[-1]['content']
            full_prompt = f"{system_instruction}\n\nUser Query: {last_message}"

            start_time = time.time()
            
            # 3. Try ScaleDown API first if configured
            if Config.SCALEDOWN_API_KEY:
                try:
                    # Prepare the payload for ScaleDown API
                    payload = {
                        "context": system_instruction,
                        "prompt": last_message,
                        "model": "gemini-2.0-flash",
                        "scaledown.rate": "auto"
                    }
                                
                    scaledown_response = requests.post(
                        f"{Config.SCALEDOWN_API_URL}/compress/raw/",
                        headers={
                            "x-api-key": Config.SCALEDOWN_API_KEY,
                            "Content-Type": "application/json"
                        },
                        json=payload,
                        timeout=Config.SCALEDOWN_TIMEOUT
                    )
                                
                    if scaledown_response.status_code == 200:
                        sd_data = scaledown_response.json()
                        compressed_prompt = (
                            sd_data.get('compressed_prompt') or 
                            sd_data.get('results', {}).get('compressed_prompt') or
                            str(sd_data)
                        )
                        # Use the compressed prompt instead of the full prompt
                        bot_response = None  # Will fallback to direct Gemini call
                    else:
                        # Log the error response for debugging
                        logger.warning(f"ScaleDown API returned {scaledown_response.status_code}: {scaledown_response.text}")
                        # Fallback to direct Gemini call if ScaleDown fails
                        bot_response = None
                except Exception as e:
                    logger.warning(f"ScaleDown API failed, falling back to direct Gemini: {e}")
                    bot_response = None
            else:
                bot_response = None
            
            # 4. Use Gemini API with either compressed or full prompt
            try:
                # Import gemini and make API call
                import google.generativeai as genai
                genai.configure(api_key=Config.GOOGLE_API_KEY)
                model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")  # Use configurable model
                model = genai.GenerativeModel(model_name)
                
                # Use compressed prompt if available from ScaleDown, otherwise use full prompt
                prompt_to_use = compressed_prompt if 'compressed_prompt' in locals() and compressed_prompt else full_prompt
                response = model.generate_content(prompt_to_use)
                bot_response = response.text
            except Exception as e:
                error_msg = str(e)
                logger.error(f"Gemini API Error: {str(e)}")
                
                # Check if it's a quota exceeded error
                if "quota" in error_msg.lower() or "429" in error_msg or "rate limit" in error_msg.lower():
                    logger.warning(f"API quota exceeded or rate limit reached: {e}")
                    # When quota is exceeded, try to provide a response based on local KB matching
                    # Get the most relevant response from the vector store
                    local_matches = query_vector_store(latest_user_msg, top_k=1)
                    if local_matches and len(local_matches) > 0:
                        # Extract the most relevant response
                        best_match = local_matches[0]
                        responses = best_match.get('responses', [])
                        if responses:
                            # Select the first response as fallback
                            bot_response = responses[0]
                        else:
                            bot_response = "Hello! I'm the NMIET Admission Bot. Due to high demand, I've reached my API quota limit. However, I can still help you with information from our knowledge base. Please ask specific questions about admissions, courses, fees, or other college-related topics, and I'll do my best to assist you based on the available information."
                    else:
                        bot_response = "Hello! I'm the NMIET Admission Bot. Due to high demand, I've reached my API quota limit. However, I can still help you with information from our knowledge base. Please ask specific questions about admissions, courses, fees, or other college-related topics, and I'll do my best to assist you based on the available information."
                else:
                    # For other errors, return error response
                    bot_response = "Hello! I'm the NMIET Admission Bot. I'm currently experiencing technical difficulties. Please try asking specific questions about admissions, courses, fees, or other college-related topics, and I'll do my best to assist you."


            latency = (time.time() - start_time) * 1000
            
            if bot_response:
                # Cache the successful response
                ResponseCache.set(query_hash, bot_response)
                
                return {
                    "response": bot_response,
                    "analytics": {
                        "latency": f"{latency:.0f}ms",
                        "tokens_saved": f"{est_tokens_saved} ({compression_pct}% Compressed)"
                    }
                }, 200
            else:
                return {"error": "Empty response from AI"}, 500

        except Exception as e:
            logger.error(f"Gemini API Error: {str(e)}")
            return {"error": "I am having trouble connecting to Google AI. Please try again."}, 500


# Session Storage
sessions = {}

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

if __name__ == '__main__':
    logger.info(f"🛡️ UniBot (ChromaDB + ScaleDown) Live on Port {Config.PORT}")
    app.run(debug=True, host='0.0.0.0', port=Config.PORT)