# 🎓 TVIT Admission Assistant Chatbot

> An AI-powered chatbot that helps students and parents get instant answers about admissions, fees, courses, and campus life at **TechVision Institute of Technology (TVIT)**.

---

## 📖 What Is This Project?

This is a **smart chatbot** built for a college admission office. Instead of students having to call or email for every question, they can just type their question and get an instant, accurate answer.

**Examples of questions it can answer:**
- *"What is the annual fee?"*
- *"What documents do I need for admission?"*
- *"Is there a hostel for girls?"*
- *"What is the placement rate?"*
- *"Tell me about the computer labs"*
- *"How do I apply for a scholarship?"*

---

## 🧠 How Does It Work? (Simple Explanation)

Think of the chatbot like a **smart customer service agent** who:

1. **First checks their handbook** (our `knowledge_base.json` file)
   - If the answer is there and they're confident → answer immediately
   - This is instant and free (no AI API call needed)

2. **If not sure, calls their expert** (Google Gemini AI)
   - But before calling, they prepare a short brief — only the relevant pages of the handbook
   - This saves time and money (fewer words = cheaper AI call)

3. **The brief is further trimmed** by ScaleDown AI
   - ScaleDown removes even more irrelevant words from the brief
   - Like highlighting only the key sentences before showing it to the expert

This approach is called **RAG (Retrieval-Augmented Generation)** — a modern AI technique used by companies like Google, Microsoft, and OpenAI.

---

## 🏗️ Project Architecture

```
Student types a question
         │
         ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 1: Search Local Knowledge Base (knowledge_base.json) │
│  → Fast keyword + fuzzy matching                        │
│  → If confident match found → answer instantly ✅       │
└──────────────────────────┬──────────────────────────────┘
                           │ (no confident match)
                           ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 2: Filter Knowledge Base                          │
│  → Remove topics not related to the question            │
│  → e.g., if asking about fees, remove sports/clubs info │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 3: ScaleDown AI Compression (Optional)            │
│  → Further reduce text at the word/sentence level       │
│  → Typical savings: 40–70% fewer tokens                 │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  STEP 4: Google Gemini AI                               │
│  → Receives compressed context + student's question     │
│  → Generates a natural, friendly, formatted answer      │
└──────────────────────────┬──────────────────────────────┘
                           │
                           ▼
              Answer displayed in the chat UI
```

---

## 📂 Project Files Explained

| File | What it does |
|------|-------------|
| `app.py` | The main backend server. Handles all the logic: receiving questions, searching the KB, calling Gemini, sending answers. |
| `knowledge_base.json` | The college's FAQ database. Contains 40+ topics with example questions and pre-written answers. |
| `index.html` | The chat interface that students see in their browser. |
| `scaledown_demo.py` | A demo script showing how ScaleDown AI compression works. Run it to see live examples. |
| `requirements.txt` | List of Python packages needed to run the project. |
| `.env` | Your secret API keys and settings. **Never share this file publicly.** |

---

## ⚙️ Setup Guide (Step by Step)

### Prerequisites
- Python 3.10 or newer installed on your computer
- A Google Gemini API key (free at [aistudio.google.com](https://aistudio.google.com/app/apikey))
- A ScaleDown API key (optional, for compression — get one at [scaledown.ai](https://blog.scaledown.ai/blog/getting-started))

### Step 1: Download the Project

```bash
git clone https://github.com/your-username/tvit-chatbot.git
cd tvit-chatbot
```

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `flask` — the web server framework
- `google-genai` — Google Gemini AI client
- `flask-limiter` — prevents spam (rate limiting)
- `flask-cors` — allows the browser to talk to the server
- `python-dotenv` — reads the `.env` file
- `requests` — makes HTTP calls to ScaleDown
- `scaledown` — ScaleDown Python SDK (optional)

### Step 3: Set Up Your API Keys

Create a file named `.env` in the project folder and add:

```env
# Required: Your Google Gemini API key
# Get it free at: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: ScaleDown AI for token compression
# Get it at: https://blog.scaledown.ai/blog/getting-started
SCALEDOWN_API_KEY=your_scaledown_api_key_here

# Server port (default is 5000, no need to change)
PORT=5000
```

### Step 4: Run the Chatbot

```bash
python app.py
```

You should see:
```
🚀 TVIT Admission Chatbot starting on port 5000...
   Gemini AI:  ✅ Ready
   ScaleDown:  ✅ Ready
   Local KB:   ✅ Ready
   Open in browser: http://localhost:5000
```

Open your browser and go to **http://localhost:5000** to start chatting!

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | Python + Flask | Web server that handles requests |
| **AI / LLM** | Google Gemini 2.5 Flash | Generates natural language answers |
| **RAG** | Local JSON + fuzzy matching | Fast, free answers from knowledge base |
| **Compression** | ScaleDown AI | Reduces tokens before sending to Gemini |
| **Frontend** | HTML5 + CSS3 + JavaScript | The chat interface students see |
| **Rate Limiting** | Flask-Limiter | Prevents spam (max 20 messages/minute) |

---

## 🔑 Key Concepts Explained Simply

### What is RAG?
**RAG = Retrieval-Augmented Generation**

Instead of training the AI on college-specific data (very expensive), we:
1. **Retrieve** relevant information from our knowledge base
2. **Augment** the AI's prompt with that information
3. **Generate** an answer using the AI

Result: The AI answers accurately about TVIT without us ever training it on TVIT data.

### What is ScaleDown AI?
ScaleDown is a service that compresses text before sending it to an AI model.

**Why does this matter?**
AI models charge per "token" (roughly per word). Our knowledge base has 40+ topics. If a student asks about fees, we don't need to send Gemini the content about sports, clubs, or ragging policy.

ScaleDown reads the question and removes irrelevant content automatically.

**Typical savings: 40–70% fewer tokens = 40–70% lower cost per message.**

### What is the Local Knowledge Base?
It's a JSON file (`knowledge_base.json`) that acts like a structured FAQ.

Each entry has:
- **tag**: The topic name (e.g., "fees", "hostel", "placement")
- **patterns**: Example questions students might ask
- **responses**: Pre-written answers

When a student asks a question, we score it against all patterns and pick the best match. If the match is confident enough, we answer directly — no AI needed!

---

## 🔧 Customization Guide

### Adding New Topics to the Knowledge Base

Open `knowledge_base.json` and add a new intent block:

```json
{
    "tag": "your_topic_name",
    "patterns": [
        "example question 1",
        "example question 2",
        "another way to ask this"
    ],
    "responses": [
        "Your detailed answer here. You can use **bold**, bullet points, etc."
    ],
    "context_set": ""
}
```

The chatbot will automatically pick up changes — no restart needed!

### Changing the AI Model

In your `.env` file:
```env
GEMINI_MODEL=gemini-2.5-flash        # Primary model
GEMINI_FALLBACK_MODEL=gemini-2.0-flash  # Used if primary fails
```

Available Gemini models:
- `gemini-2.5-flash` — Fast and capable (recommended)
- `gemini-2.5-pro` — More powerful, slower, costs more
- `gemini-2.0-flash` — Older but reliable fallback

### Adjusting When to Use Local KB vs Gemini

In `.env`:
```env
LOCAL_KB_FIRST=1          # 1 = try local KB first (recommended)
LOCAL_KB_MIN_SCORE=4.0    # Minimum confidence score to use local KB directly
```

Higher `LOCAL_KB_MIN_SCORE` = more questions go to Gemini (more accurate but costs more)
Lower `LOCAL_KB_MIN_SCORE` = more questions answered locally (faster, free, but less flexible)

---

## 🐛 Troubleshooting

### "Gemini API key missing" error
→ Make sure your `.env` file exists and has `GEMINI_API_KEY=your_key_here`

### Chatbot gives wrong answers
→ Add more patterns to the relevant intent in `knowledge_base.json`
→ Lower `LOCAL_KB_MIN_SCORE` in `.env` to let Gemini handle more questions

### Server won't start (port already in use)
→ Change `PORT=5001` in `.env` and try again

### ScaleDown compression not working
→ This is optional — the chatbot works fine without it
→ Check that `SCALEDOWN_API_KEY` is set correctly in `.env`

---

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serves the chat interface (index.html) |
| `/chat` | POST | Send a message, get a response |
| `/api/knowledge` | GET | Returns the full knowledge base (for dashboard) |
| `/health` | GET | Check if the server is running |

**Example `/chat` request:**
```json
POST /chat
{
    "message": "What is the hostel fee?",
    "session_id": "student-123"
}
```

**Example response:**
```json
{
    "response": "The hostel fee at TVIT is ₹95,000 per year...",
    "analytics": {
        "latency": "342ms",
        "tokens_saved": "~200 tokens (60% local filter)"
    }
}
```

---

## 👨‍💻 Created By

**Tejas** — Full Stack Developer

---

## 📄 License

This project is for educational purposes. Feel free to use and modify it for your own college or institution.
