# RAG Chatbot

AI-powered chatbot using Retrieval-Augmented Generation with MongoDB Atlas vector search, Azure OpenAI, and Spring Boot API integration.

## Architecture

```
┌─────────────┐     ┌──────────────────────────────────────────┐     ┌────────────────┐
│   Next.js   │────▶│              FastAPI Backend              │────▶│  Spring Boot   │
│  Frontend   │◀────│                                          │◀────│     APIs       │
│  (React)    │ SSE │  ┌──────────┐  ┌────────┐  ┌──────────┐ │     │  (External)    │
└─────────────┘     │  │ RAG Chain│─▶│ Vector │─▶│  Azure   │ │     └────────────────┘
                    │  │          │  │ Search │  │  OpenAI  │ │
                    │  └──────────┘  └────────┘  └──────────┘ │
                    └────────────────────┬─────────────────────┘
                                         │
                                    ┌────┴─────┐
                                    │ MongoDB  │
                                    │  Atlas   │
                                    └──────────┘
```

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- MongoDB Atlas cluster with vector search index
- Azure OpenAI resource

### 1. Configure environment
```bash
cp .env.example .env
# Edit .env with your credentials
```

### 2. Run with Docker
```bash
docker compose up --build
```
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

### 3. Run locally (development)

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## MongoDB Atlas Setup

Your collection should have documents with this structure:
```json
{
  "question": "How do I reset my password?",
  "answer": "Go to Settings > Security > Reset Password...",
  "embedding": [0.012, -0.034, ...]  // 1536-dimensional vector
}
```

Create a vector search index named `vector_index`:
```json
{
  "fields": [
    {
      "type": "vector",
      "path": "embedding",
      "numDimensions": 1536,
      "similarity": "cosine"
    }
  ]
}
```

## Adding New Spring Boot API Integrations

1. Add tool definition in `backend/app/chat/function_registry.py`
2. Add HTTP method in `backend/app/services/springboot_client.py`
3. Register handler in `backend/app/chat/rag_chain.py` (`TOOL_HANDLERS` dict)

## Tech Stack

- **Backend:** Python 3.11, FastAPI, Motor (async MongoDB), OpenAI SDK
- **Frontend:** Next.js 14, React 18, TypeScript, Tailwind CSS
- **AI:** Azure OpenAI (GPT-4o + text-embedding-ada-002)
- **Database:** MongoDB Atlas with vector search
- **Auth:** JWT (PyJWT + Bearer tokens)
- **Deployment:** Docker Compose
