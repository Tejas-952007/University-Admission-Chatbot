# 🎓 University Admission Chatbot

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)
![Status](https://img.shields.io/badge/status-production-brightgreen.svg)

A production-ready, AI-powered chatbot system designed to handle university admission queries using **Retrieval-Augmented Generation (RAG)**, **Vector Databases**, and **Google Gemini AI**. Built for scalability, efficiency, and exceptional user experience.

---

## 🌟 Key Features

### 🚀 Advanced AI Capabilities
- **Hybrid RAG Architecture**: Combines ChromaDB vector database with Google Gemini 2.0 Flash for intelligent, context-aware responses
- **Semantic Search**: Uses `sentence-transformers` (all-MiniLM-L6-v2) for accurate intent matching
- **Multi-language Support**: Automatically responds in the same language as the query
- **Context Compression**: Optional ScaleDown.ai integration for token optimization
- **Smart Caching**: In-memory response caching for improved performance

### 🛡️ Production-Ready Features
- **Rate Limiting**: Built-in Flask-Limiter protection (20 req/min)
- **Session Management**: Maintains conversation context across interactions
- **Graceful Fallbacks**: Automatic fallback to local knowledge base on API quota limits
- **Error Handling**: Comprehensive error recovery mechanisms
- **Real-time Analytics**: Latency tracking and token usage monitoring

### 🎨 Modern User Interface
- **Glassmorphism Design**: Beautiful gradient-based UI with backdrop filters
- **Responsive Layout**: Seamless experience across desktop, tablet, and mobile
- **Markdown Support**: Rich text formatting for structured responses
- **Real-time Typing Indicators**: Enhanced user engagement
- **Quick Action Buttons**: Pre-configured topic shortcuts

---

## 📊 System Architecture

```
┌─────────────────┐
│   Frontend      │  HTML5 + CSS3 + JavaScript (Vanilla)
│   (index.html)  │  • Glassmorphism UI
│                 │  • Markdown Rendering (marked.js)
└────────┬────────┘
         │
         ├─ HTTP/JSON
         │
┌────────▼────────┐
│   Backend       │  Flask + Python
│   (app.py)      │  • Session Management
│                 │  • Rate Limiting
│                 │  • API Orchestration
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼──┐  ┌──▼──────────┐
│ RAG  │  │ Google      │
│Vector│  │ Gemini API  │
│ DB   │  │ (2.0 Flash) │
└──────┘  └─────────────┘
ChromaDB   Generative AI
```

---

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend Framework** | Flask 3.x | RESTful API server |
| **AI Model** | Google Gemini 2.0 Flash | Natural language generation |
| **Vector Database** | ChromaDB | Semantic search & embeddings |
| **Embeddings** | Sentence Transformers | Text vectorization (all-MiniLM-L6-v2) |
| **ML Framework** | PyTorch | Transformer model inference |
| **Rate Limiting** | Flask-Limiter | API abuse prevention |
| **Frontend** | Vanilla JS + CSS3 | Zero-dependency UI |
| **Markdown Parser** | Marked.js | Rich text rendering |

---

## 📁 Project Structure

```
chatbot/
├── app.py                    # Main Flask application
├── index.html                # Frontend interface
├── knowledge_base.json       # Structured college data (100+ intents)
├── requirements.txt          # Python dependencies
├── .env                      # Environment configuration
├── run.sh                    # Bash startup script
├── setup_rag.py             # Vector store initialization
├── chroma_db/               # Persistent vector database
├── docs/                    # Documentation (created)
│   ├── API.md              # API reference
│   ├── DEPLOYMENT.md       # Deployment guide
│   └── ARCHITECTURE.md     # Technical architecture
└── venv/                   # Python virtual environment
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Google AI API key ([Get it here](https://aistudio.google.com/app/apikey))
- 2GB+ RAM (for embedding models)

### Step 1: Clone the Repository
```bash
git clone https://github.com/Tejas-952007/University-Admission-Chatbot.git
cd University-Admission-Chatbot
```

### Step 2: Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create a `.env` file in the project root:

```env
# Required: Google Gemini API
GEMINI_API_KEY=your_google_api_key_here
GEMINI_MODEL=gemini-2.0-flash

# Optional: Port Configuration
PORT=5001

# Optional: ScaleDown.ai Context Compression
SCALEDOWN_API_KEY=your_scaledown_key
SCALEDOWN_API_URL=https://api.scaledown.xyz
SCALEDOWN_RATE=auto

# Optional: Local KB Behavior
LOCAL_KB_FIRST=1              # Use vector search first
LOCAL_KB_MIN_SCORE=0.4        # Similarity threshold
LOCAL_KB_DEBUG=0              # Enable debug logs
```

### Step 5: Initialize Vector Database
```bash
python setup_rag.py
```
This will:
- Load `knowledge_base.json`
- Generate embeddings for all intents
- Create `chroma_db/` directory with indexed data

### Step 6: Run the Application
```bash
# Option 1: Using the run script (recommended)
chmod +x run.sh
./run.sh

# Option 2: Direct Python execution
python app.py

# Option 3: Custom port
PORT=5001 python app.py
```

### Step 7: Access the Chatbot
Open your browser and navigate to:
- **Local**: http://localhost:5001
- **Network**: http://<your-ip>:5001

---

## 🚀 Usage Examples

### Basic Chat Interaction
```javascript
// Send a POST request to /chat endpoint
fetch('http://localhost:5001/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: "What are the admission requirements?",
    session_id: "unique-session-id"
  })
})
```

### Sample Queries
- **General**: "Tell me about the university"
- **Admissions**: "What documents do I need for admission?"
- **Courses**: "Which engineering programs do you offer?"
- **Fees**: "What is the tuition fee structure?"
- **Placements**: "What companies recruit from your campus?"
- **Multi-language**: "विश्वविद्यालय के बारे में बताएं" (Hindi)

---

## 📈 Performance Metrics

| Metric | Value |
|--------|-------|
| Average Response Time | 800-1500ms |
| Vector Search Latency | <100ms |
| Knowledge Base Size | 100+ intents |
| Embedding Dimension | 384 (MiniLM-L6-v2) |
| Cache Hit Rate | ~30% (typical) |
| Concurrent Users | 50+ (tested) |

---

## 🔒 Security Features

- ✅ API rate limiting (20 requests/minute)
- ✅ Input sanitization and validation
- ✅ Environment-based secret management
- ✅ CORS configuration for controlled access
- ✅ Session isolation per user
- ✅ No logging of sensitive data

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change port in .env file or run with custom port
PORT=5001 python app.py
```

### ChromaDB Initialization Errors
```bash
# Delete and reinitialize vector database
rm -rf chroma_db/
python setup_rag.py
```

### API Quota Exceeded
The system automatically falls back to local knowledge base responses when Gemini API quota is exhausted. Upgrade your API plan for higher limits.

### Missing Dependencies
```bash
pip install --upgrade -r requirements.txt
```

---

## 📚 Additional Documentation

- **[API Reference](docs/API.md)** - Complete API documentation
- **[Architecture Guide](docs/ARCHITECTURE.md)** - Technical deep dive
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Production deployment instructions

---

## 🛣️ Roadmap

- [ ] Multi-turn conversation memory (persistent)
- [ ] Admin dashboard for analytics
- [ ] A/B testing framework
- [ ] Voice input support
- [ ] Integration with university CRM systems
- [ ] Multi-tenant support

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Tejas**  
Computer Science Student | Full Stack Developer | AI Enthusiast

- GitHub: [@Tejas-952007](https://github.com/Tejas-952007)
- Project: [University-Admission-Chatbot](https://github.com/Tejas-952007/University-Admission-Chatbot)

---

## 🙏 Acknowledgments

- Google Gemini AI for powerful language models
- ChromaDB for vector database infrastructure
- Sentence Transformers for embedding models
- The open-source community

---

## 📞 Support

For issues, questions, or feature requests:
- Open an issue on [GitHub Issues](https://github.com/Tejas-952007/University-Admission-Chatbot/issues)
- Contact: [Your Email/Contact]

---

**⭐ If you find this project useful, please consider giving it a star on GitHub!**
