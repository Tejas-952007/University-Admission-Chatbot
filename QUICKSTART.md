# ⚡ Quick Start Guide

Get your University Admission Chatbot up and running in less than 5 minutes!

---

## 📋 Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] Git installed
- [ ] 4GB RAM available
- [ ] 2GB free disk space
- [ ] Internet connection
- [ ] Google Gemini API key ([Get one free here](https://aistudio.google.com/app/apikey))

---

## 🚀 Installation (3 Steps)

### Step 1: Clone & Navigate

```bash
git clone https://github.com/Tejas-952007/University-Admission-Chatbot.git
cd University-Admission-Chatbot
```

### Step 2: Setup Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure & Initialize

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API key
nano .env  # or use any text editor
# Set: GEMINI_API_KEY=your_actual_key_here

# Initialize vector database
python setup_rag.py
```

---

## ▶️ Run the Application

```bash
python app.py
```

**Output:**
```
2024-02-17 00:37:42 - UniBot-Backend - INFO - ✅ ChromaDB Vector Store Initialized Successfully
2024-02-17 00:37:42 - UniBot-Backend - INFO - ✅ Vector Store Initialized with 100 intents
2024-02-17 00:37:42 - UniBot-Backend - INFO - 🛡️ UniBot (ChromaDB + ScaleDown) Live on Port 5001
 * Running on http://127.0.0.1:5001
 * Running on http://192.168.0.105:5001
```

**Access:** Open http://localhost:5001 in your browser

---

## 🎯 Try It Out

### Sample Questions to Ask

1. **General Information**
   - "Tell me about the university"
   - "What courses do you offer?"

2. **Admissions**
   - "What are the admission requirements?"
   - "How do I apply?"
   - "What documents do I need?"

3. **Fees & Scholarships**
   - "What is the tuition fee?"
   - "Are scholarships available?"

4. **Placements**
   - "Which companies recruit from here?"
   - "What is the average placement package?"

5. **Multilingual**
   - "विश्वविद्यालय के बारे में बताओ" (Hindi)
   - "Cuéntame sobre la universidad" (Spanish)

---

## 🛠️ Common Issues

### Issue: Port 5000 Already in Use

**Solution:** Run on a different port

```bash
PORT=5001 python app.py
```

Or update `.env`:
```env
PORT=5001
```

### Issue: ModuleNotFoundError

**Solution:** Install missing dependencies

```bash
pip install -r requirements.txt
```

### Issue: GEMINI_API_KEY Not Found

**Solution:** Add API key to `.env`

```bash
# Edit .env file
nano .env

# Add this line:
GEMINI_API_KEY=your_actual_api_key_here
```

### Issue: Vector Database Not Initialized

**Solution:** Run setup script

```bash
python setup_rag.py
```

---

## 📱 Using the Chatbot

### Interface Overview

```
┌─────────────────────────────────────┐
│  Header: TVIT Admission Assistant   │
├─────────────────────────────────────┤
│ Sidebar      │  Chat Window         │
│              │                       │
│ • General    │  [Messages appear     │
│ • Admissions │   here]               │
│ • Intl       │                       │
│              │                       │
│              │  [Type message...]    │
└──────────────┴──────────────────────┘
```

### Tips for Best Results

✅ **Do:**
- Ask specific questions
- Use natural language
- Ask follow-up questions
- Try different languages

❌ **Don't:**
- Send very long messages (>500 chars)
- Spam requests (rate limit: 20/min)
- Ask unrelated questions

---

## 🔧 Configuration Options

### Basic Configuration (.env)

```env
# Required
GEMINI_API_KEY=your_key_here

# Optional
PORT=5001
LOCAL_KB_FIRST=1           # Use vector search first
LOCAL_KB_MIN_SCORE=0.4     # Similarity threshold
```

### Advanced Configuration

See [.env.example](.env.example) for all available options.

---

## 📊 Monitoring

### Check Application Health

```bash
# View logs
tail -f backend.log

# Check if running
curl http://localhost:5001/
```

### Performance Metrics

The chatbot displays real-time analytics:
- **Latency**: Response generation time
- **Tokens Saved**: Context compression stats

---

## 🛑 Stopping the Application

Press `Ctrl+C` in the terminal where the app is running.

---

## 🚀 Next Steps

### For Development
1. Read [CONTRIBUTING.md](CONTRIBUTING.md)
2. Check [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
3. Review [docs/API.md](docs/API.md)

### For Production Deployment
1. Read [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
2. Set up SSL certificate
3. Configure Nginx reverse proxy
4. Enable monitoring

### For Customization
1. Edit `knowledge_base.json` to add your university's data
2. Run `python setup_rag.py` to rebuild vector database
3. Customize `index.html` for your branding
4. Update college name in `app.py` prompt

---

## 📚 Full Documentation

| Document | Description |
|----------|-------------|
| [README.md](README.md) | Complete project overview |
| [API.md](docs/API.md) | API endpoints documentation |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture |
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Production deployment guide |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution guidelines |
| [CHANGELOG.md](CHANGELOG.md) | Version history |

---

## 🆘 Getting Help

- **Issues**: [GitHub Issues](https://github.com/Tejas-952007/University-Admission-Chatbot/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Tejas-952007/University-Admission-Chatbot/discussions)
- **Email**: [Your contact email]

---

## ⏱️ Time to Production

| Task | Time | Difficulty |
|------|------|------------|
| **Quick Start** | 5 min | Easy |
| **Customization** | 30 min | Medium |
| **Local Deployment** | 1 hour | Medium |
| **Production Deployment** | 3-4 hours | Hard |

---

**Congratulations! You're now ready to use the University Admission Chatbot!** 🎉

For more detailed information, check out the [full README](README.md).
