# 🎓 TVIT Admission Assistant Chatbot

> An AI-powered chatbot that gives students and parents **instant answers** about admissions, fees, courses, scholarships, and campus life at **TechVision Institute of Technology (TVIT)** — available 24/7, no waiting, no phone calls.

<br>

## 🎬 Live Demo

> Click the thumbnail below to watch the full demo video:

[![Watch Demo Video](demo/Screenshot%20from%202026-02-18%2022-39-40.png)](demo/Screencast%20from%202026-02-18%2022-38-20.mp4)

> *The chatbot running live on a local network — answering real student queries instantly.*

<br>

## 📸 Screenshots

### 💬 Chat Interface — Asking About Help Topics
![Chat Interface](demo/Screenshot%20from%202026-02-18%2022-39-40.png)
> The clean, modern chat interface. The student typed **"help"** and the bot instantly listed all the topics it can answer — without calling any AI API. Response time: **instant (local)**.

---

### 🌐 Multi-Language Support — Hindi Query Answered
![Hindi Query](demo/Screenshot%20from%202026-02-18%2022-39-48.png)
> Student asked **"kya muze contact number de sakte ho"** (Hindi: *"Can you give me the contact number?"*) — the bot understood and replied with the correct contact details. Also shows the **"department in college"** query returning Computer Lab Facilities.

---

### 📊 Placement Information — Rich Formatted Response
![Placement Info](demo/Screenshot%20from%202026-02-18%2022-40-04.png)
> Student asked **"average placement"** — the bot returned a beautifully formatted response with:
> - 🚀 Highest Package: ₹28 LPA (Amazon)
> - 📈 Average Package: ₹7.5 LPA
> - 🤝 Top Recruiters: TCS, Infosys, Capgemini, Accenture, J.P. Morgan
>
> Notice the analytics bar: **⚡ instant (local) | 🌿 100% tokens saved** — answered from the local knowledge base, zero AI API cost!

<br>

---

## 📖 What Is This Project?

This is a **smart chatbot** built for a college admission office. Instead of students having to call or email for every question, they can just type and get an instant, accurate answer.

**Examples of questions it handles:**
- *"What is the annual fee?"*
- *"What documents do I need for admission?"*
- *"Is there a hostel for girls?"*
- *"What is the placement rate?"*
- *"Tell me about the computer labs"*
- *"How do I apply for a scholarship?"*
- *"kya muze contact number de sakte ho"* (Hindi supported!)

<br>

---

## 🧠 How Does It Work? (Simple Explanation)

Think of the chatbot like a **smart customer service agent** who:

1. **First checks their handbook** (`knowledge_base.json`)
   - If the answer is there and they're confident → answer **immediately** (no AI cost!)
   - This is instant and free

2. **If not sure, calls their expert** (Google Gemini AI)
   - But before calling, they prepare a **short brief** — only the relevant pages of the handbook
   - This saves time and money (fewer words = cheaper AI call)

3. **The brief is further trimmed** by ScaleDown AI
   - ScaleDown removes even more irrelevant words from the brief
   - Typical savings: **40–70% fewer tokens per request**

This approach is called **RAG (Retrieval-Augmented Generation)** — the same technique used by Google, Microsoft, and OpenAI in their enterprise AI products.

<br>

---

## 🏗️ System Architecture

### Diagram 1 — Full System Flow

[![System Architecture](https://mermaid.ink/img/pako:eNqdlFtv2kAQhf_KiLwkakxMuKRBbSQuhRhIggJ9slG12OPgsp6luwuEQv571xcilLYqqZ-84_3O2TM78rbgiwALdSiEXKz9GZMaxm2PwDyNU3eklwGShgsYMmleJmdgWTe78WaBChj8WKLSkaAdNN3WjGlwSKMMmY8eRRTgc3GmYz7J5JopOnwYjeHCGOkdtNwOZ2oOTebPkQKP2GJRXGzy_a1kP7S3I2TSn8FA-Ix71Cex5hg8oaGUsZnv19-mZl38rgS9ZHw79Rv5QiLcfIZK0faoJSiM0kR3TPuzHXw5dR1SmplKg9QapUd2rMCCkm3DAqWf7NXCHE-BYisMJme_q3_KxO8F-K_6cabfcTsRNz2BftOjR4zFCiGSEjmuEs_I9Iu08qhifzA2ULaq-1rehU7ahe52ZNJjW6wJGo5H4-RE0BLxQqJS0WvmbnqqxtABtmIRZ1OOO7h1D-Chk7Q5KqqkFJhS8XnzM_G3rt4EBonB0k-ud_JWfEkH8o77VSGEaUwM0qBMWdE-wG0aoOd2hXjiCF2MI4rSEE_pq3VZrFqhmYOZR10klEyb2SKml5JxYOml5FJOJpUtetk4yShmcgOxmWIOoTmU2kHf7TDOp2aq4C6pH1jZmVUu2E8FB-aOyHg9oloIUjg5MIBBthikbr3Rw71pS7bNDH32TemNCdZIWsDrJ5WwUsPquS-4kPWTMAzPlZamn3UShIfAlxwo1Vi5wo4AbnPARlbF6yOAXg6E1Wu0p0cA_RzAsGKeI4D2PgNeXpf_5HBSK9dqYemQ6f6TyQIeMp3_8GnlTLl0iR9LR4RpvhcYvPcGnf2MXFWrtb_dYOEcCjHKmEWB-S9vC3qGcfqHDpicF15efgGFuN2Z?type=png)](https://mermaid.live/edit#pako:eNqdlFtv2kAQhf_KiLwkakxMuKRBbSQuhRhIggJ9slG12OPgsp6luwuEQv571xcilLYqqZ-84_3O2TM78rbgiwALdSiEXKz9GZMaxm2PwDyNU3eklwGShgsYMmleJmdgWTe78WaBChj8WKLSkaAdNN3WjGlwSKMMmY8eRRTgc3GmYz7J5JopOnwYjeHCGOkdtNwOZ2oOTebPkQKP2GJRXGzy_a1kP7S3I2TSn8FA-Ix71Cex5hg8oaGUsZnv19-mZl38rgS9ZHw79Rv5QiLcfIZK0faoJSiM0kR3TPuzHXw5dR1SmplKg9QapUd2rMCCkm3DAqWf7NXCHE-BYisMJme_q3_KxO8F-K_6cabfcTsRNz2BftOjR4zFCiGSEjmuEs_I9Iu08qhifzA2ULaq-1rehU7ahe52ZNJjW6wJGo5H4-RE0BLxQqJS0WvmbnqqxtABtmIRZ1OOO7h1D-Chk7Q5KqqkFJhS8XnzM_G3rt4EBonB0k-ud_JWfEkH8o77VSGEaUwM0qBMWdE-wG0aoOd2hXjiCF2MI4rSEE_pq3VZrFqhmYOZR10klEyb2SKml5JxYOml5FJOJpUtetk4yShmcgOxmWIOoTmU2kHf7TDOp2aq4C6pH1jZmVUu2E8FB-aOyHg9oloIUjg5MIBBthikbr3Rw71pS7bNDH32TemNCdZIWsDrJ5WwUsPquS-4kPWTMAzPlZamn3UShIfAlxwo1Vi5wo4AbnPARlbF6yOAXg6E1Wu0p0cA_RzAsGKeI4D2PgNeXpf_5HBSK9dqYemQ6f6TyQIeMp3_8GnlTLl0iR9LR4RpvhcYvPcGnf2MXFWrtb_dYOEcCjHKmEWB-S9vC3qGcfqHDpicF15efgGFuN2Z)

> *Click the diagram to open and edit it on mermaid.live*

---

### Diagram 2 — RAG Pipeline (How AI Retrieval Works)

[![RAG Pipeline](https://mermaid.ink/img/pako:eNqNU2Fv2jAQ_Sun9MumlomuwFY-TAqDRYiu7QLsi1NNJrkQF-cc2aYMSv_7nJBp2UYlLFmR7_LevXtnP3uxStDrg5dKtYkzri3chBGBW2a9WGpeZBD6AXMb7kWBUhBCC0K0WuATly1_vcyRLCYQIKHmVih6OBCUKxEa4zIGs8GfaMjC0Swcj76PIpoi13EGK1IbickSfyy4wXePRlFEX9a73RbOYYXbjdIJ5NzGmaBlo4A_Z_48-Dq6nUU0pkdXDDRKJ40sTAYQK6eNbESCrHISc0ECCq3ywjZIAhaMbkehP3N66n808sQc4D8dnFMCGy0sGrAZAiezQd1gCKHV-uTEVJ_gEEdK_nFyMmCT333C1CqNDYrJJUvR8YtKcTPxnmXKWJRHUleskDzGcgRHsh0m-eIYY5d12ueQOwF10jy8pvnufsbuCitysauGCzd8-1fr0yGbxlziUG0I_HFEM7VCgs_OY43GiHKQnXbrQxsK1HEp1PAnN8T_Ss4N6jdsatdJqfZtaeX-2xpNWXUP9a10My0trk-14dNh0_egQvrViPYVa92S3UqszpAKKftnnbTTw-5FrKTS_bM0TS-M1U58nxRhE-P4D4g28i5en4AIa0DvqtdLL08AuE4OiI-Lbpz2TkAENSDtXmN78QrAuwAvR51zkbhX_uy5y5tX7z3heuW9vPwCldJJXQ==?type=png)](https://mermaid.live/edit#pako:eNqNU2Fv2jAQ_Sun9MumlomuwFY-TAqDRYiu7QLsi1NNJrkQF-cc2aYMSv_7nJBp2UYlLFmR7_LevXtnP3uxStDrg5dKtYkzri3chBGBW2a9WGpeZBD6AXMb7kWBUhBCC0K0WuATly1_vcyRLCYQIKHmVih6OBCUKxEa4zIGs8GfaMjC0Swcj76PIpoi13EGK1IbickSfyy4wXePRlFEX9a73RbOYYXbjdIJ5NzGmaBlo4A_Z_48-Dq6nUU0pkdXDDRKJ40sTAYQK6eNbESCrHISc0ECCq3ywjZIAhaMbkehP3N66n808sQc4D8dnFMCGy0sGrAZAiezQd1gCKHV-uTEVJ_gEEdK_nFyMmCT333C1CqNDYrJJUvR8YtKcTPxnmXKWJRHUleskDzGcgRHsh0m-eIYY5d12ueQOwF10jy8pvnufsbuCitysauGCzd8-1fr0yGbxlziUG0I_HFEM7VCgs_OY43GiHKQnXbrQxsK1HEp1PAnN8T_Ss4N6jdsatdJqfZtaeX-2xpNWXUP9a10My0trk-14dNh0_egQvrViPYVa92S3UqszpAKKftnnbTTw-5FrKTS_bM0TS-M1U58nxRhE-P4D4g28i5en4AIa0DvqtdLL08AuE4OiI-Lbpz2TkAENSDtXmN78QrAuwAvR51zkbhX_uy5y5tX7z3heuW9vPwCldJJXQ==)

> *Click the diagram to open and edit it on mermaid.live*

---

### Diagram 3 — Decision Flow (When Local KB vs Gemini AI is used)

[![Decision Flow](https://mermaid.ink/img/pako:eNqdlFtv2kAQhf_KyHkBKSDubVCbiktIETQpdaWqtaNqscfYZZlBuxsQIvnvXV9ARGolEr9Yls93ds7Z1e6dgEN0uuBEkrdBLJSB70OfwD6zkueaxxDJwOwRtUmYHspQqVzDpO-5KFQQw5QDIe23T0vircRwgb_nQmP1j7bq3GfSzyB3sB8wRYk1DNAnN2CFn55ziTtIJU-fk0UMFch-wfVHaFVrT9C7c-slr0d6iwrGpI0gI3c-jRSiFf9CxdD7OoaAtfGpEIBMB3sov7Cf8vbo_iE3H42n3iiRxlqnISaIa2CSO1AocZMaGV4ngS6iWHmeZei51h-HvCXojX0a8GqtUGsrXyJpaNUq72qwRhXY-grYHWbs7c0X75Z5IRFucZVQ4tMie1ca1XYlkkLHBWCVGXE_2X9DvWbStjeFASYbDA_V3U-ybD9RZ1U1bFVjyNvy6UdiYhAk5M6kIcovkDu2bdwoxcr20PdGQsq5CJbdk3lq-Tw-sTpu9aGKfFftks3SkT0uPIiFmbMBwo2tdsGoIbRdHSbQZmfjzyBKpOxetKJWB9uXAUtW3Ysoii61UbbHLjHhKZAehYKpd0SzJc5jGm9gmgUTta-wNj-DSTfrlYg9EDlRQ9HGq3OIwSEKNq6a_1rjotPsdKL6KWS3-_VQetLfQPULCKOWfc5INDkQzXoD39f_QziX4KxQrUQS2rtq75gYV9mtFQq1dJ6f_wJrnorX?type=png)](https://mermaid.live/edit#pako:eNqdlFtv2kAQhf_KyHkBKSDubVCbiktIETQpdaWqtaNqscfYZZlBuxsQIvnvXV9ARGolEr9Yls93ds7Z1e6dgEN0uuBEkrdBLJSB70OfwD6zkueaxxDJwOwRtUmYHspQqVzDpO-5KFQQw5QDIe23T0vircRwgb_nQmP1j7bq3GfSzyB3sB8wRYk1DNAnN2CFn55ziTtIJU-fk0UMFch-wfVHaFVrT9C7c-slr0d6iwrGpI0gI3c-jRSiFf9CxdD7OoaAtfGpEIBMB3sov7Cf8vbo_iE3H42n3iiRxlqnISaIa2CSO1AocZMaGV4ngS6iWHmeZei51h-HvCXojX0a8GqtUGsrXyJpaNUq72qwRhXY-grYHWbs7c0X75Z5IRFucZVQ4tMie1ca1XYlkkLHBWCVGXE_2X9DvWbStjeFASYbDA_V3U-ybD9RZ1U1bFVjyNvy6UdiYhAk5M6kIcovkDu2bdwoxcr20PdGQsq5CJbdk3lq-Tw-sTpu9aGKfFftks3SkT0uPIiFmbMBwo2tdsGoIbRdHSbQZmfjzyBKpOxetKJWB9uXAUtW3Ysoii61UbbHLjHhKZAehYKpd0SzJc5jGm9gmgUTta-wNj-DSTfrlYg9EDlRQ9HGq3OIwSEKNq6a_1rjotPsdKL6KWS3-_VQetLfQPULCKOWfc5INDkQzXoD39f_QziX4KxQrUQS2rtq75gYV9mtFQq1dJ6f_wJrnorX)

> *Click the diagram to open and edit it on mermaid.live*

<br>

---

## 📂 Project Files

| File | What it does |
|------|-------------|
| `app.py` | The main backend server. Handles all logic: receiving questions, searching the KB, calling Gemini, sending answers. |
| `knowledge_base.json` | The college's FAQ database. Contains 40+ topics with example questions and pre-written answers. |
| `index.html` | The chat interface that students see in their browser. |
| `scaledown_demo.py` | A demo script showing how ScaleDown AI compression works. Run it to see live examples. |
| `requirements.txt` | List of Python packages needed to run the project. |
| `.env` | Your secret API keys and settings. **Never share this file publicly.** |
| `demo/` | Demo video and screenshots of the chatbot in action. |

<br>

---

## ⚙️ Setup Guide

### Prerequisites
- Python 3.10 or newer
- A Google Gemini API key — free at [aistudio.google.com](https://aistudio.google.com/app/apikey)
- A ScaleDown API key — optional, at [scaledown.ai](https://blog.scaledown.ai/blog/getting-started)

### Step 1: Clone the Repository

```bash
git clone https://github.com/Tejas-952007/University-Admission-Chatbot.git
cd University-Admission-Chatbot
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure API Keys

Create a `.env` file in the project folder:

```env
# Required — Google Gemini AI
# Get your free key at: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your_gemini_api_key_here

# Optional — ScaleDown AI (token compression, saves cost)
SCALEDOWN_API_KEY=your_scaledown_api_key_here

# Server port (default: 5000)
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

Open **http://localhost:5000** in your browser and start chatting!

<br>

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | Python 3.10 + Flask | Web server that handles all requests |
| **AI / LLM** | Google Gemini 2.5 Flash | Generates natural language answers |
| **RAG** | Local JSON + fuzzy matching | Instant, free answers from knowledge base |
| **Compression** | ScaleDown AI | Reduces tokens before sending to Gemini |
| **Frontend** | HTML5 + CSS3 + JavaScript | The chat interface students see |
| **Rate Limiting** | Flask-Limiter | Prevents spam (max 20 messages/minute) |

<br>

---

## 🔑 Key Concepts (Explained Simply)

### What is RAG?
**RAG = Retrieval-Augmented Generation**

Instead of training the AI on college-specific data (very expensive), we:
1. **Retrieve** relevant information from our knowledge base
2. **Augment** the AI's prompt with that information
3. **Generate** an answer using the AI

Result: The AI answers accurately about TVIT without us ever training it on TVIT data.

### What is ScaleDown AI?
ScaleDown compresses text before sending it to an AI model.

**Why does this matter?**
AI models charge per "token" (roughly per word). Our knowledge base has 40+ topics. If a student asks about fees, we don't need to send Gemini the content about sports, clubs, or ragging policy.

ScaleDown reads the question and removes irrelevant content automatically.
**Typical savings: 40–70% fewer tokens = 40–70% lower cost per message.**

### What is the Local Knowledge Base?
It's a JSON file (`knowledge_base.json`) that acts like a structured FAQ.

Each entry has:
- **tag**: The topic name (e.g., `"fees"`, `"hostel"`, `"placement"`)
- **patterns**: Example questions students might ask
- **responses**: Pre-written answers

When a student asks a question, we score it against all patterns and pick the best match. If confident enough, we answer directly — **no AI API call, zero cost, instant response!**

<br>

---

## 🔧 Customization

### Adding New Topics to the Knowledge Base

Open `knowledge_base.json` and add a new intent block anywhere in the `"intents"` array:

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

> ✅ The chatbot auto-reloads changes — no server restart needed!

### Changing the AI Model

In your `.env` file:
```env
GEMINI_MODEL=gemini-2.5-flash           # Primary model (fast + capable)
GEMINI_FALLBACK_MODEL=gemini-2.0-flash  # Used if primary fails
```

<br>

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| `GEMINI_API_KEY missing` error | Make sure `.env` exists with `GEMINI_API_KEY=your_key` |
| Chatbot gives wrong answers | Add more patterns to the relevant intent in `knowledge_base.json` |
| Port already in use | Change `PORT=5001` in `.env` |
| ScaleDown not working | It's optional — chatbot works fine without it |
| Server won't start | Run `pip install -r requirements.txt` again |

<br>

---

## 📡 API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serves the chat interface |
| `/chat` | POST | Send a message, get a response |
| `/api/knowledge` | GET | Returns the full knowledge base |
| `/health` | GET | Server health check |

**Example `/chat` request:**
```json
POST /chat
Content-Type: application/json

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
        "latency": "instant (local)",
        "tokens_saved": "100% (answered from local KB: hostel)"
    }
}
```

<br>

---

## 👨‍💻 Created By

**Tejas** — Full Stack Developer

[![GitHub](https://img.shields.io/badge/GitHub-Tejas--952007-181717?style=flat&logo=github)](https://github.com/Tejas-952007)

---

## 📄 License

This project is for educational purposes. Feel free to use and adapt it for your own college or institution.
