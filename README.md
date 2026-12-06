# Insurance Support Agent 🤖

An AI-powered Insurance Support Chatbot built using Python, FastAPI, Gemini API, RAG, and ChromaDB.

## 📌 Project Overview

Insurance Support Agent helps users get answers to general health and motor insurance questions using an AI-powered Retrieval-Augmented Generation (RAG) system.

Users can ask questions, upload insurance PDF documents, and receive context-based responses from the knowledge base.

## 🚀 Features

- AI-powered insurance chatbot
- Retrieval-Augmented Generation (RAG)
- Gemini API integration
- PDF upload and text extraction
- ChromaDB vector database
- Health and motor insurance support
- Human support escalation with ticket IDs
- Basic security checks
- Local conversation and ticket logging

## 🛠️ Tech Stack

- Python
- FastAPI
- Google Gemini API
- ChromaDB
- HTML, CSS, JavaScript
- PyPDF

## 📂 Project Structure

```text
Insurance-Support-Agent/
│
├── main.py
├── rag.py
├── security.py
├── integrations.py
├── requirements.txt
├── .env.example
├── START_WINDOWS.bat
│
├── static/
├── knowledge_base/
├── docs/
└── README.md
```

## ⚙️ Installation & Setup

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Insurance-Support-Agent
```

2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate the environment:

```bash
source .venv/Scripts/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Create your environment file:

```bash
cp .env.example .env
```

6. Add your Gemini API key inside `.env`:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

7. Run the application:

```bash
python main.py
```

8. Open in your browser:

```text
http://127.0.0.1:8000
```

## 🧪 Testing

Try asking:

- What documents are required for a motor claim?
- Who arranges the vehicle survey?
- Can I repair before inspection?
- Why can a claim be rejected?
- Can the chatbot approve claims?

## 🔐 Security Note

Never upload your `.env` file or expose your API keys publicly. Use `.env.example` as a template.

## ⚠️ Disclaimer

This is an educational/demo project. It provides general insurance information and cannot approve claims, process payments, or modify insurance policies.

## 👨‍💻 Author

**Sujal Likhitkar**

AI & Machine Learning Student
