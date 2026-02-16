# 🏗️ System Architecture

Technical architecture documentation for the University Admission Chatbot.

---

## Table of Contents

1. [High-Level Architecture](#high-level-architecture)
2. [Component Details](#component-details)
3. [Data Flow](#data-flow)
4. [Technology Stack](#technology-stack)
5. [RAG Implementation](#rag-implementation)
6. [Performance Optimization](#performance-optimization)
7. [Security Architecture](#security-architecture)

---

## High-Level Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Browser    │  │   Mobile     │  │   API        │      │
│  │   (Desktop)  │  │   (Web)      │  │   Clients    │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                  │                  │              │
│         └──────────────────┼──────────────────┘              │
│                            │                                 │
└────────────────────────────┼─────────────────────────────────┘
                             │ HTTP/JSON
┌────────────────────────────▼─────────────────────────────────┐
│                    APPLICATION LAYER                         │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              Flask Application (app.py)               │  │
│  ├───────────────────────────────────────────────────────┤  │
│  │  • Request Handling    • Session Management           │  │
│  │  • Rate Limiting       • Error Recovery               │  │
│  │  • Response Caching    • Analytics Tracking           │  │
│  └───────────┬─────────────────────────────┬─────────────┘  │
│              │                             │                 │
└──────────────┼─────────────────────────────┼─────────────────┘
               │                             │
      ┌────────▼────────┐          ┌────────▼────────┐
      │                 │          │                 │
┌─────▼───────────────┐ │  ┌───────▼──────────────┐  │
│   RAG LAYER         │ │  │   AI LAYER           │  │
│  ┌───────────────┐  │ │  │  ┌───────────────┐  │  │
│  │   ChromaDB    │◄─┼─┘  │  │  Google       │  │  │
│  │   Vector DB   │  │    │  │  Gemini API   │  │  │
│  ├───────────────┤  │    │  ├───────────────┤  │  │
│  │ Sentence      │  │    │  │ Model:        │  │  │
│  │ Transformers  │  │    │  │ gemini-2.0-   │  │  │
│  │ (Embeddings)  │  │    │  │ flash         │  │  │
│  └───────────────┘  │    │  └───────────────┘  │  │
└─────────────────────┘    └─────────────────────┘  │
         │                          │                │
         │                          │                │
┌────────▼──────────────────────────▼────────────────▼────┐
│                    DATA LAYER                           │
│  ┌──────────────────┐  ┌──────────────────┐            │
│  │ knowledge_base   │  │   chroma_db/     │            │
│  │ .json            │  │   (Persistent    │            │
│  │ (100+ intents)   │  │   Vector Store)  │            │
│  └──────────────────┘  └──────────────────┘            │
└─────────────────────────────────────────────────────────┘
```

---

## Component Details

### 1. Frontend Layer (index.html)

**Technology**: Vanilla JavaScript, HTML5, CSS3

**Responsibilities**:
- User interface rendering
- Message input/output handling
- Markdown parsing (marked.js)
- Real-time analytics display
- Session management (client-side)

**Key Features**:
```javascript
// Session Generation
const sessionId = `session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;

// Message Handling
async function sendMessage() {
  const response = await fetch('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id: sessionId })
  });
  // Process and display response
}
```

**Design Pattern**: Single Page Application (SPA)

---

### 2. Application Layer (Flask Backend)

**File**: `app.py` (432 lines)

**Core Modules**:

#### a) Configuration Management
```python
class Config:
    PORT = int(os.getenv("PORT", 5000))
    GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
    MAX_MESSAGE_LENGTH = 500
    RATE_LIMIT = "20 per minute"
    # ... other configs
```

#### b) Session Manager
```python
sessions = {}  # In-memory storage

# Session lifecycle
sessions[session_id].append({"role": "user", "content": message})
sessions[session_id] = sessions[session_id][-6:]  # Keep last 6 messages
```

#### c) Response Cache
```python
class ResponseCache:
    _cache = {}  # In-memory LRU cache (max 1000 items)
    
    @staticmethod
    def get(key):
        return ResponseCache._cache.get(key)
```

#### d) AI Service Layer
```python
class AIService:
    @staticmethod
    def get_chat_response(history):
        # 1. Vector search for relevant context
        # 2. Build system prompt
        # 3. Call Gemini API
        # 4. Handle errors and fallbacks
        # 5. Return response with analytics
```

**Design Patterns**:
- Service Layer Pattern (AIService)
- Singleton Pattern (ResponseCache)
- Factory Pattern (Intent matching)

---

### 3. RAG (Retrieval-Augmented Generation) Layer

**Components**:

#### a) Vector Database (ChromaDB)
```python
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(
    name="knowledge_base",
    metadata={"hnsw:space": "cosine"}
)
```

**Specifications**:
- **Algorithm**: HNSW (Hierarchical Navigable Small World)
- **Distance Metric**: Cosine similarity
- **Embedding Dimension**: 384
- **Storage**: Persistent disk storage

#### b) Embedding Model
```python
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
```

**Model Details**:
- **Architecture**: Transformer-based (BERT variant)
- **Parameters**: 22.7M
- **Max Tokens**: 256
- **Output Dimension**: 384
- **Performance**: ~3.5k sentences/sec (CPU)

#### c) Semantic Search Pipeline
```python
def query_vector_store(query, top_k=3):
    # 1. Encode query to embedding vector
    query_embedding = embedding_model.encode([query])
    
    # 2. Search vector database
    results = vector_collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )
    
    # 3. Return top-k similar intents
    return formatted_results
```

**Flow**:
```
User Query → Embedding → Vector Search → Top-K Intents → Context
```

---

### 4. AI Generation Layer

**Provider**: Google AI (Gemini)

**Model**: gemini-2.0-flash

**Configuration**:
```python
import google.generativeai as genai
genai.configure(api_key=Config.GOOGLE_API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash")
```

**Prompt Structure**:
```python
prompt = f"""
You are TVIT Admission Assistant.

### RULES
1. Answer based ONLY on provided context
2. Respond in same language as query
3. Format as Markdown
...

### CONTEXT
{relevant_intents_from_vector_db}

User Query: {user_message}
"""
```

**Fallback Strategy**:
1. **Primary**: Gemini API call
2. **On Quota Error**: Return local KB response
3. **On Network Error**: Cached response (if available)

---

## Data Flow

### Query Processing Pipeline

```
┌─────────────┐
│ User Query  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│ Input           │
│ Validation      │  • Check length (max 500 chars)
│                 │  • Sanitize input
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Cache Lookup    │  • Generate query hash (MD5)
│                 │  • Check ResponseCache
└──────┬──────────┘
       │
       ├─ Cache Hit ──→ Return cached response
       │
       ▼ Cache Miss
┌─────────────────┐
│ Vector Search   │  • Encode query to embedding
│                 │  • Query ChromaDB (top-5)
│                 │  • Filter by similarity threshold
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Context         │  • Build system prompt
│ Preparation     │  • Include relevant intents
│                 │  • Add conversation history
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ AI Generation   │  • Call Gemini API
│                 │  • Handle rate limits
│                 │  • Apply fallback if needed
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Response        │  • Parse Markdown
│ Processing      │  • Calculate analytics
│                 │  • Cache response
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Return to       │
│ Client          │
└─────────────────┘
```

**Latency Breakdown** (typical):
```
Vector Search:      50-100ms    (5-10%)
Context Build:      10-20ms     (1-2%)
API Call:          600-1200ms   (60-80%)
Processing:         20-50ms     (2-5%)
─────────────────────────────────────
Total:             800-1500ms   (100%)
```

---

## Technology Stack

### Backend Dependencies

```
flask==3.0.0              # Web framework
flask-cors==4.0.0         # CORS handling
flask-limiter==3.5.0      # Rate limiting
python-dotenv==1.0.0      # Environment management
requests==2.31.0          # HTTP client
gunicorn==21.2.0          # Production server
google-genai==0.3.0       # Gemini API client
chromadb==0.4.22          # Vector database
sentence-transformers==2.3.1  # Embeddings
torch==2.1.0              # ML framework
```

### Frontend Dependencies

**CDN Resources**:
- Marked.js 11.0.0 (Markdown parser)
- Google Fonts (Playfair Display, IBM Plex Sans)

---

## RAG Implementation

### Knowledge Base Structure

**File**: `knowledge_base.json`

```json
{
  "intents": [
    {
      "tag": "greeting",
      "patterns": ["hi", "hello", "hey"],
      "responses": ["Hello! How can I help you?"],
      "context_set": ""
    }
  ]
}
```

### Vector Store Initialization

**Script**: `setup_rag.py`

```python
def initialize_vector_store():
    # 1. Load knowledge base
    with open('knowledge_base.json', 'r') as f:
        kb_data = json.load(f)
    
    # 2. Process each intent
    for idx, intent in enumerate(kb_data['intents']):
        combined_text = " ".join(intent['patterns']) + " " + \
                       " ".join(intent['responses'])
        documents.append(combined_text)
    
    # 3. Generate embeddings
    embeddings = embedding_model.encode(documents)
    
    # 4. Store in ChromaDB
    collection.add(
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
```

### Similarity Scoring

**Calculation**:
```python
similarity_score = 1 - cosine_distance
```

**Thresholds**:
- **High Confidence**: similarity > 0.7
- **Medium Confidence**: 0.4 < similarity < 0.7
- **Low Confidence**: similarity < 0.4 (use full KB)

---

## Performance Optimization

### 1. Response Caching

**Implementation**:
```python
query_hash = hashlib.md5(user_message.lower().encode()).hexdigest()
cached = ResponseCache.get(query_hash)
if cached:
    return {"response": cached, "analytics": {"latency": "0ms (Cached)"}}
```

**Benefits**:
- 0ms latency for repeated queries
- Reduced API costs
- Better user experience

### 2. Context Compression

**Optional Integration**: ScaleDown.ai

```python
payload = {
    "context": system_instruction,
    "prompt": user_message,
    "scaledown.rate": "auto"
}
response = requests.post(
    f"{SCALEDOWN_API_URL}/compress/raw/",
    json=payload
)
```

**Token Savings**: 20-40% (typical)

### 3. Vector Search Optimization

**HNSW Parameters**:
- **ef_construction**: 200 (default)
- **M**: 16 (default)
- **Query Time**: O(log N)

### 4. Session Context Windowing

```python
sessions[session_id] = sessions[session_id][-6:]  # Keep last 6 messages
```

**Benefits**:
- Reduced prompt size
- Lower latency
- Focused context

---

## Security Architecture

### 1. API Key Management

```python
# ✅ Good: Environment variables
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")

# ❌ Bad: Hardcoded keys
GOOGLE_API_KEY = "AIza..."  # Never do this!
```

### 2. Rate Limiting

```python
limiter = Limiter(
    get_remote_address,
    app=app,
    storage_uri="memory://",
    default_limits=["20 per minute"]
)
```

### 3. Input Validation

```python
if not user_message:
    return jsonify({"error": "Empty message"}), 400

if len(user_message) > Config.MAX_MESSAGE_LENGTH:
    return jsonify({"error": "Message too long"}), 400
```

### 4. CORS Configuration

**Development**:
```python
CORS(app)  # Allow all origins
```

**Production**:
```python
CORS(app, origins=["https://yourdomain.com"])
```

---

## Scalability Considerations

### Current Limitations

| Resource | Limit | Bottleneck |
|----------|-------|------------|
| Sessions | In-memory | Server RAM |
| Cache | 1000 items | Memory |
| Rate Limit | 20/min | Per IP |
| Vector DB | Local disk | I/O speed |

### Scaling Strategies

**Horizontal Scaling**:
```
Load Balancer
     │
     ├─→ Flask Instance 1 ─→ Shared Redis (sessions)
     ├─→ Flask Instance 2 ─→ Shared ChromaDB (vector store)
     └─→ Flask Instance 3 ─→ Shared Cache
```

**Vertical Scaling**:
- Increase RAM for larger caches
- Use GPU for faster embeddings
- SSD for vector database

---

## Monitoring & Observability

### Built-in Analytics

```python
{
  "analytics": {
    "latency": "1245ms",
    "tokens_saved": "150 (30% Compressed)"
  }
}
```

### Logging

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("UniBot-Backend")
```

**Log Output**:
```
2024-02-17 00:37:42 - UniBot-Backend - INFO - ✅ Vector Store Initialized with 100 intents
2024-02-17 00:37:42 - UniBot-Backend - INFO - 🛡️ UniBot Live on Port 5001
```

### Future Metrics (Planned)

- Request/response histograms
- Error rate tracking
- Cache hit ratio
- Vector search latency percentiles

---

## Deployment Architecture

### Development
```
Client ←→ Flask (Debug Mode) ←→ Local ChromaDB
          Port: 5001
          Host: 0.0.0.0
```

### Production (Recommended)
```
             Nginx (Reverse Proxy)
                    │
                    ▼
          Gunicorn (4 workers)
                    │
                    ▼
          Flask Application
                    │
       ┌────────────┼────────────┐
       ▼            ▼            ▼
   Redis      ChromaDB      Gemini API
  (Sessions)  (Vectors)     (Cloud)
```

**Command**:
```bash
gunicorn --workers 4 --bind 0.0.0.0:5001 app:app
```

---

## Future Architecture Enhancements

### 1. Microservices Architecture

```
API Gateway
     │
     ├─→ Chat Service (Flask)
     ├─→ Vector Service (FastAPI + ChromaDB)
     ├─→ Analytics Service (Node.js)
     └─→ Admin Service (React + Django)
```

### 2. Event-Driven Architecture

```
User Query → Message Queue (RabbitMQ) → Worker Pool → Response Cache
```

### 3. Multi-Model Support

```
Router
  │
  ├─→ Gemini (General queries)
  ├─→ GPT-4 (Complex reasoning)
  └─→ Claude (Long context)
```

---

## Technical Debt & Improvements

### Current Issues

1. **In-memory sessions**: Lost on restart
2. **No persistence**: Cache not saved to disk
3. **Single-threaded**: Flask default mode
4. **No monitoring**: Limited observability

### Planned Improvements

- [ ] Redis for session storage
- [ ] PostgreSQL for analytics
- [ ] Prometheus metrics
- [ ] Docker containerization
- [ ] Kubernetes orchestration
- [ ] CI/CD pipeline

---

## References

- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Sentence Transformers](https://www.sbert.net/)
- [Google Gemini API](https://ai.google.dev/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)

---

**Last Updated**: February 2024  
**Version**: 2.0.0  
**Maintainer**: Tejas
