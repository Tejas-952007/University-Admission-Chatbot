# ==========================================
#  University Admission Chatbot - Optimized Version
#  Created by: Tejas
#  Description: Production-ready AI chatbot with RAG, optimized for accuracy and performance
# ==========================================

import os
import logging
import time
import json
import hashlib
from functools import lru_cache
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta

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

import google.generativeai as genai

# ==========================================
# Configuration & Logging
# ==========================================
load_dotenv(override=True)

# Enhanced logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('chatbot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("UniBot-Optimized")


class Config:
    """Centralized configuration with validation"""
    
    # Core Settings
    PORT = int(os.getenv("PORT", 5001))
    MAX_MESSAGE_LENGTH = int(os.getenv("MAX_MESSAGE_LENGTH", 500))
    RATE_LIMIT = os.getenv("RATE_LIMIT", "30 per minute")
    
    # API Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
    
    if not GEMINI_API_KEY:
        raise ValueError("❌ Missing GEMINI_API_KEY in environment variables!")
    
    # RAG Configuration
    VECTOR_TOP_K = int(os.getenv("VECTOR_TOP_K", 5))
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", 0.65))
    MIN_RELEVANT_INTENTS = int(os.getenv("MIN_RELEVANT_INTENTS", 2))
    
    # Cache Configuration
    CACHE_ENABLED = bool(int(os.getenv("CACHE_ENABLED", 1)))
    CACHE_SIZE = int(os.getenv("CACHE_SIZE", 1000))
    CACHE_TTL = int(os.getenv("CACHE_TTL", 3600))  # 1 hour
    
    # Session Configuration
    SESSION_MAX_HISTORY = int(os.getenv("SESSION_MAX_HISTORY", 10))
    SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT", 1800))  # 30 minutes
    
    # Performance Tuning
    ENABLE_CONTEXT_COMPRESSION = bool(int(os.getenv("ENABLE_CONTEXT_COMPRESSION", 1)))
    MAX_CONTEXT_TOKENS = int(os.getenv("MAX_CONTEXT_TOKENS", 2000))
    
    # Debug
    DEBUG_MODE = bool(int(os.getenv("DEBUG_MODE", 0)))


# ==========================================
# Flask App Setup
# ==========================================
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
CORS(app, origins=os.getenv("CORS_ORIGINS", "*").split(","))

limiter = Limiter(
    get_remote_address,
    app=app,
    storage_uri="memory://",
    default_limits=[Config.RATE_LIMIT]
)


# ==========================================
# Vector Store Initialization
# ==========================================
class VectorStore:
    """Optimized vector store manager"""
    
    def __init__(self):
        self.client = None
        self.collection = None
        self.embedding_model = None
        self._initialize()
    
    def _initialize(self):
        """Initialize ChromaDB and embedding model"""
        try:
            # Initialize ChromaDB with optimized settings
            self.client = chromadb.PersistentClient(
                path="./chroma_db",
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Create or get collection
            self.collection = self.client.get_or_create_collection(
                name="knowledge_base",
                metadata={"hnsw:space": "cosine"}
            )
            
            # Load embedding model with caching
            device = "cuda" if torch.cuda.is_available() else "cpu"
            self.embedding_model = SentenceTransformer(
                'all-MiniLM-L6-v2',
                device=device
            )
            
            logger.info(f"✅ Vector Store initialized ({device.upper()}, {self.collection.count()} intents)")
            
        except Exception as e:
            logger.error(f"❌ Vector Store initialization failed: {e}")
            raise
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Semantic search with improved accuracy"""
        if not self.embedding_model or not self.collection:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode(
                [query],
                show_progress_bar=False
            ).tolist()
            
            # Search with metadata filtering
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format and score results
            formatted_results = []
            for i in range(len(results['ids'][0])):
                distance = results['distances'][0][i]
                similarity = 1 - distance
                
                # Only include high-confidence results
                if similarity >= Config.SIMILARITY_THRESHOLD:
                    intent_data = {
                        "tag": results['metadatas'][0][i]['tag'],
                        "patterns": json.loads(results['metadatas'][0][i]['patterns']),
                        "responses": json.loads(results['metadatas'][0][i]['responses']),
                        "similarity_score": round(similarity, 3),
                        "confidence": self._get_confidence_level(similarity)
                    }
                    formatted_results.append(intent_data)
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"❌ Vector search failed: {e}")
            return []
    
    @staticmethod
    def _get_confidence_level(similarity: float) -> str:
        """Determine confidence level"""
        if similarity >= 0.85:
            return "high"
        elif similarity >= 0.70:
            return "medium"
        else:
            return "low"


# Initialize vector store
vector_store = VectorStore()


# ==========================================
# Smart Cache System
# ==========================================
class SmartCache:
    """LRU cache with TTL support"""
    
    def __init__(self, max_size: int = 1000, ttl: int = 3600):
        self._cache: Dict[str, Tuple[str, float]] = {}
        self.max_size = max_size
        self.ttl = ttl
        self.hits = 0
        self.misses = 0
    
    def get(self, key: str) -> Optional[str]:
        """Get cached value if not expired"""
        if key in self._cache:
            value, timestamp = self._cache[key]
            if time.time() - timestamp < self.ttl:
                self.hits += 1
                return value
            else:
                del self._cache[key]
        
        self.misses += 1
        return None
    
    def set(self, key: str, value: str):
        """Set value with timestamp"""
        if len(self._cache) >= self.max_size:
            # Remove oldest entry
            oldest_key = min(self._cache, key=lambda k: self._cache[k][1])
            del self._cache[oldest_key]
        
        self._cache[key] = (value, time.time())
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            "size": len(self._cache),
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": f"{hit_rate:.1f}%"
        }


# Initialize cache
response_cache = SmartCache(
    max_size=Config.CACHE_SIZE,
    ttl=Config.CACHE_TTL
) if Config.CACHE_ENABLED else None


# ==========================================
# Session Manager
# ==========================================
class SessionManager:
    """Manage user sessions with automatic cleanup"""
    
    def __init__(self):
        self._sessions: Dict[str, Dict] = {}
        self._last_cleanup = time.time()
    
    def get_session(self, session_id: str) -> List[Dict]:
        """Get or create session"""
        self._cleanup_if_needed()
        
        if session_id not in self._sessions:
            self._sessions[session_id] = {
                "history": [],
                "last_activity": time.time(),
                "created_at": time.time()
            }
        else:
            self._sessions[session_id]["last_activity"] = time.time()
        
        return self._sessions[session_id]["history"]
    
    def add_message(self, session_id: str, role: str, content: str):
        """Add message to session with truncation"""
        session = self.get_session(session_id)
        session.append({"role": role, "content": content})
        
        # Keep only recent messages
        if len(session) > Config.SESSION_MAX_HISTORY:
            self._sessions[session_id]["history"] = session[-Config.SESSION_MAX_HISTORY:]
    
    def _cleanup_if_needed(self):
        """Remove expired sessions"""
        if time.time() - self._last_cleanup > 300:  # Every 5 minutes
            current_time = time.time()
            expired = [
                sid for sid, data in self._sessions.items()
                if current_time - data["last_activity"] > Config.SESSION_TIMEOUT
            ]
            for sid in expired:
                del self._sessions[sid]
            
            if expired:
                logger.info(f"🧹 Cleaned up {len(expired)} expired sessions")
            
            self._last_cleanup = current_time
    
    def get_stats(self) -> Dict:
        """Get session statistics"""
        return {
            "active_sessions": len(self._sessions),
            "total_messages": sum(len(s["history"]) for s in self._sessions.values())
        }


# Initialize session manager
session_manager = SessionManager()


# ==========================================
# Context Builder (Token-Optimized)
# ==========================================
class ContextBuilder:
    """Build optimized context from knowledge base"""
    
    @staticmethod
    def build_context(query: str) -> Tuple[str, Dict]:
        """Build context using RAG with token optimization"""
        stats = {
            "total_intents": 0,
            "selected_intents": 0,
            "compression_ratio": 0,
            "method": "unknown"
        }
        
        try:
            # Perform vector search
            relevant_intents = vector_store.search(query, top_k=Config.VECTOR_TOP_K)
            stats["total_intents"] = Config.VECTOR_TOP_K
            stats["selected_intents"] = len(relevant_intents)
            
            if relevant_intents:
                # Use compressed context
                context = ContextBuilder._format_compressed_context(relevant_intents)
                stats["method"] = "rag_compressed"
                stats["compression_ratio"] = ContextBuilder._estimate_compression(
                    selected=len(relevant_intents),
                    total=100  # Approximate total intents
                )
            else:
                # Fallback to full knowledge base
                with open('knowledge_base.json', 'r') as f:
                    kb_data = json.load(f)
                stats["total_intents"] = len(kb_data.get('intents', []))
                stats["selected_intents"] = stats["total_intents"]
                context = json.dumps(kb_data, indent=None)  # No indent for compression
                stats["method"] = "full_kb"
                stats["compression_ratio"] = 0
            
            return context, stats
            
        except Exception as e:
            logger.error(f"❌ Context building failed: {e}")
            return "{}", stats
    
    @staticmethod
    def _format_compressed_context(intents: List[Dict]) -> str:
        """Format intents in compact JSON (no whitespace)"""
        # Remove unnecessary fields and compress
        compressed_intents = []
        for intent in intents:
            compressed_intents.append({
                "tag": intent["tag"],
                "info": intent["responses"][0] if intent["responses"] else "",
                "conf": intent["confidence"]
            })
        
        return json.dumps({"intents": compressed_intents}, separators=(',', ':'))
    
    @staticmethod
    def _estimate_compression(selected: int, total: int) -> int:
        """Estimate compression percentage"""
        if total == 0:
            return 0
        return int((1 - selected / total) * 100)


# ==========================================
# Prompt Engineering (Optimized)
# ==========================================
class PromptEngine:
    """Generate optimized prompts for better responses"""
    
    SYSTEM_TEMPLATE = """You are an expert University Admission Assistant AI for TechVision Institute of Technology (TVIT).

CORE RESPONSIBILITIES:
- Provide accurate admission guidance based on the knowledge base
- Answer queries professionally and warmly
- Maintain conversation context

CRITICAL RULES:
1. ACCURACY: Only use information from the provided context - never hallucinate
2. CLARITY: Format responses in clear, well-structured Markdown
3. LANGUAGE: Always respond in the SAME language as the user's query
4. COMPLETENESS: Address all parts of multi-part questions
5. HONESTY: Say "I don't have this information" if context is insufficient
6. GUIDANCE: Suggest contacting admissions office for complex/missing information

RESPONSE FORMAT:
- Use bullet points for lists
- Use tables for comparisons
- Use bold for emphasis
- Keep responses concise yet comprehensive

CONTEXT:
{context}

Remember: Accuracy and helpfulness are paramount. When uncertain, be honest."""
    
    @staticmethod
    def build_prompt(query: str, context: str, conversation_history: List[Dict] = None) -> str:
        """Build optimized prompt with context and history"""
        
        # Build system instruction
        system_prompt = PromptEngine.SYSTEM_TEMPLATE.format(context=context)
        
        # Add conversation history context (last 3 exchanges)
        if conversation_history and len(conversation_history) > 0:
            recent_history = conversation_history[-6:]  # Last 3 exchanges (user + assistant)
            history_text = "\n\nRECENT CONVERSATION:\n"
            for msg in recent_history:
                role = "User" if msg["role"] == "user" else "Assistant"
                history_text += f"{role}: {msg['content'][:100]}...\n"
            system_prompt += history_text
        
        # Final prompt
        final_prompt = f"{system_prompt}\n\nCURRENT USER QUERY: {query}\n\nYour response:"
        
        return final_prompt


# ==========================================
# AI Service (Enhanced with ScaleDown.ai)
# ==========================================
class AIService:
    """Enhanced AI service with ScaleDown.ai, retry logic and fallbacks"""
    
    def __init__(self):
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
        
        # ScaleDown.ai configuration
        self.scaledown_enabled = bool(os.getenv("SCALEDOWN_API_KEY"))
        if self.scaledown_enabled:
            self.scaledown_api_key = os.getenv("SCALEDOWN_API_KEY")
            self.scaledown_url = os.getenv("SCALEDOWN_API_URL", "https://api.scaledown.xyz")
            self.scaledown_timeout = int(os.getenv("SCALEDOWN_TIMEOUT_SECONDS", 10))
            logger.info("✅ ScaleDown.ai integration enabled")
    
    def _compress_with_scaledown(self, context: str, query: str) -> Tuple[Optional[str], Dict]:
        """Compress context using ScaleDown.ai API"""
        if not self.scaledown_enabled:
            return None, {"scaledown": "disabled"}
        
        try:
            payload = {
                "context": context,
                "prompt": query,
                "model": Config.GEMINI_MODEL,
                "scaledown.rate": os.getenv("SCALEDOWN_RATE", "auto")
            }
            
            response = requests.post(
                f"{self.scaledown_url}/compress/raw/",
                headers={
                    "x-api-key": self.scaledown_api_key,
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=self.scaledown_timeout
            )
            
            if response.status_code == 200:
                sd_data = response.json()
                compressed_prompt = (
                    sd_data.get('compressed_prompt') or 
                    sd_data.get('results', {}).get('compressed_prompt')
                )
                
                if compressed_prompt:
                    # Calculate compression stats
                    original_size = len(context) + len(query)
                    compressed_size = len(compressed_prompt)
                    compression_ratio = int((1 - compressed_size / original_size) * 100)
                    
                    logger.info(f"✅ ScaleDown compression: {compression_ratio}%")
                    return compressed_prompt, {
                        "scaledown": "success",
                        "compression_ratio": compression_ratio,
                        "original_chars": original_size,
                        "compressed_chars": compressed_size
                    }
            
            logger.warning(f"⚠️ ScaleDown API returned {response.status_code}")
            return None, {"scaledown": "failed", "status": response.status_code}
            
        except Exception as e:
            logger.warning(f"⚠️ ScaleDown API error: {e}")
            return None, {"scaledown": "error", "message": str(e)}
    
    def get_response(self, query: str, session_id: str) -> Tuple[str, Dict]:
        """Get AI response with optimizations and ScaleDown.ai compression"""
        start_time = time.time()
        
        # Check cache first
        if response_cache:
            cache_key = hashlib.md5(query.lower().strip().encode()).hexdigest()
            cached_response = response_cache.get(cache_key)
            if cached_response:
                return cached_response, {
                    "latency_ms": 0,
                    "source": "cache",
                    "tokens_saved": "100%",
                    "scaledown": "skipped_cache"
                }
        
        try:
            # Get session history
            history = session_manager.get_session(session_id)
            
            # Build context
            context, context_stats = ContextBuilder.build_context(query)
            
            # Build initial prompt
            prompt = PromptEngine.build_prompt(query, context, history)
            
            # Try ScaleDown.ai compression
            scaledown_stats = {}
            compressed_prompt, scaledown_stats = self._compress_with_scaledown(context, query)
            
            if compressed_prompt:
                # Use compressed prompt
                final_prompt = compressed_prompt
                logger.info("🗜️ Using ScaleDown-compressed prompt")
            else:
                # Use original prompt
                final_prompt = prompt
                logger.info("📝 Using original prompt (ScaleDown unavailable)")
            
            # Generate response with safety settings
            response = self.model.generate_content(
                final_prompt,
                safety_settings={
                    'HARASSMENT': 'block_none',
                    'HATE_SPEECH': 'block_none',
                    'SEXUALLY_EXPLICIT': 'block_none',
                    'DANGEROUS_CONTENT': 'block_none'
                }
            )
            
            bot_response = response.text
            
            # Cache the response
            if response_cache:
                response_cache.set(cache_key, bot_response)
            
            # Update session
            session_manager.add_message(session_id, "user", query)
            session_manager.add_message(session_id, "assistant", bot_response)
            
            # Calculate metrics
            latency_ms = int((time.time() - start_time) * 1000)
            
            # Combine analytics
            analytics = {
                "latency_ms": latency_ms,
                "source": "ai",
                "compression": f"{context_stats['compression_ratio']}%",
                "intents_used": context_stats['selected_intents'],
                "method": context_stats['method'],
                "scaledown": scaledown_stats.get('scaledown', 'disabled'),
                "scaledown_compression": f"{scaledown_stats.get('compression_ratio', 0)}%" if scaledown_stats.get('scaledown') == 'success' else 'N/A'
            }
            
            return bot_response, analytics
            
        except Exception as e:
            logger.error(f"❌ AI generation failed: {e}")
            return self._get_fallback_response(query), {
                "latency_ms": int((time.time() - start_time) * 1000),
                "source": "fallback",
                "error": str(e)
            }
    
    def _get_fallback_response(self, query: str) -> str:
        """Fallback to local knowledge base on API failure"""
        try:
            # Try to match from vector store
            matches = vector_store.search(query, top_k=1)
            if matches and matches[0]['responses']:
                return matches[0]['responses'][0]
        except:
            pass
        
        return """I apologize, but I'm experiencing technical difficulties at the moment. 

Here are alternative ways to get help:
- 📞 Call admissions office: [Contact Number]
- 📧 Email: admissions@tvit.edu
- 🌐 Visit: https://tvit.edu/admissions

Please try again in a few moments."""



# Initialize AI service
ai_service = AIService()


# ==========================================
# Input Validation
# ==========================================
class InputValidator:
    """Validate and sanitize user input"""
    
    @staticmethod
    def validate_message(message: str) -> Tuple[bool, Optional[str]]:
        """Validate message and return (is_valid, error_message)"""
        
        if not message or not message.strip():
            return False, "Message cannot be empty"
        
        if len(message) > Config.MAX_MESSAGE_LENGTH:
            return False, f"Message too long (max {Config.MAX_MESSAGE_LENGTH} characters)"
        
        # Remove excessive whitespace
        cleaned = ' '.join(message.split())
        
        # Check for spam patterns
        if len(set(cleaned)) < 5 and len(cleaned) > 20:
            return False, "Message appears to be spam"
        
        return True, None
    
    @staticmethod
    def sanitize_message(message: str) -> str:
        """Sanitize message"""
        # Remove excessive whitespace
        cleaned = ' '.join(message.split())
        # Remove potential injection attempts
        cleaned = cleaned.replace('<script>', '').replace('</script>', '')
        return cleaned.strip()


# ==========================================
# API Routes
# ==========================================

@app.route('/')
def index():
    """Serve main page"""
    return send_from_directory('.', 'index.html')


@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "2.0.0-optimized",
        "components": {
            "vector_db": "ok" if vector_store.collection else "error",
            "cache": "ok" if response_cache else "disabled",
            "sessions": "ok"
        },
        "stats": {
            "cache": response_cache.get_stats() if response_cache else {},
            "sessions": session_manager.get_stats()
        }
    }), 200


@app.route('/api/knowledge')
def get_knowledge():
    """Get full knowledge base"""
    try:
        with open('knowledge_base.json', 'r') as f:
            return jsonify(json.load(f)), 200
    except Exception as e:
        logger.error(f"Failed to load knowledge base: {e}")
        return jsonify({"error": "Knowledge base unavailable"}), 500


@app.route('/chat', methods=['POST'])
@limiter.limit(Config.RATE_LIMIT)
def chat():
    """Main chat endpoint with enhanced validation and processing"""
    try:
        # Parse request
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON"}), 400
        
        message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')
        
        # Validate input
        is_valid, error_msg = InputValidator.validate_message(message)
        if not is_valid:
            return jsonify({"error": error_msg}), 400
        
        # Sanitize input
        message = InputValidator.sanitize_message(message)
        
        # Log request
        if Config.DEBUG_MODE:
            logger.info(f"📨 Query from {session_id}: {message[:50]}...")
        
        # Get AI response
        response, analytics = ai_service.get_response(message, session_id)
        
        # Return response
        return jsonify({
            "response": response,
            "analytics": {
                "latency": f"{analytics['latency_ms']}ms",
                "source": analytics['source'],
                "compression": analytics.get('compression', 'N/A'),
                "cache_stats": response_cache.get_stats() if response_cache else {}
            },
            "timestamp": datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"❌ Chat endpoint error: {e}")
        return jsonify({
            "error": "An error occurred processing your request",
            "message": "Please try again or contact support"
        }), 500


# ==========================================
# Main Entry Point
# ==========================================
if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("🚀 University Admission Chatbot - Optimized Version")
    logger.info("=" * 60)
    logger.info(f"📊 Configuration:")
    logger.info(f"   - Port: {Config.PORT}")
    logger.info(f"   - Model: {Config.GEMINI_MODEL}")
    logger.info(f"   - Cache: {'Enabled' if Config.CACHE_ENABLED else 'Disabled'}")
    logger.info(f"   - Rate Limit: {Config.RATE_LIMIT}")
    logger.info(f"   - Similarity Threshold: {Config.SIMILARITY_THRESHOLD}")
    logger.info("=" * 60)
    
    app.run(
        debug=Config.DEBUG_MODE,
        host='0.0.0.0',
        port=Config.PORT
    )
