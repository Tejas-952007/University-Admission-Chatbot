# TVIT Admission Assistant Chatbot

A smart, AI-powered admission assistant designed for **TechVision Institute of Technology (TVIT)**. This chatbot helps students and parents with inquiries about admissions, fees, courses, placements, and campus facilities.

## 🚀 Features

*   **Hybrid Intelligence**: Combines a local JSON Knowledge Base for instant, accurate college-specific answers with **Google Gemini AI** for handling complex, conversational queries.
*   **Smart Fallback**: Automatically switches between local data and the LLM to save costs and ensure 100% uptime.
*   **Context Compression**: Uses `Scaledown.ai` techniques to keep prompts efficient.
*   **Responsive UI**: A modern, glassmorphism-styled web interface that works on mobile and desktop.
*   **Real-time Analytics**: Displays latency and token usage stats for every message.

## 🛠️ Tech Stack

*   **Backend**: Python, Flask, Flask-Limiter
*   **AI/LLM**: Google Gemini 2.0 Flash
*   **Frontend**: HTML5, CSS3 (Vanilla), JavaScript
*   **Data**: JSON-based Knowledge Graph

## 📂 Project Structure

*   `app.py`: Main Flask server and AI logic.
*   `index.html`: The frontend user interface.
*   `knowledge_base.json`: Structured data about the college (Fees, Courses, etc.).
*   `requirements.txt`: Python dependencies.

## ⚙️ Setup & Run

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/tvit-chatbot.git
    cd tvit-chatbot
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up environment variables:**
    Create a `.env` file and add your API key:
    ```env
    GEMINI_API_KEY=your_google_api_key_here
    PORT=5000
    ```

4.  **Run the application:**
    ```bash
    python app.py
    ```
    Open `http://localhost:5000` in your browser.

## 👨‍💻 Created By

**Tejas** - *Full Stack Developer*
