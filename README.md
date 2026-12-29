# Ask your PDF

A full-stack RAG app: upload a PDF, ask questions, and get answers with page citations.


**Live demo:** https://ask-your-pdf-js3v.onrender.com (free hosting, so the first load may take a minute)

![Chat with page citations](docs/screenshot.png)

![Login page](docs/login.png)

## Features
- Sign up and JWT login; each user can search only their own documents
- PDF text extraction, overlapping word-based chunks, and local embeddings
- Vector similarity search with pgvector
- Answers from Gemini with page numbers, instructed to say "I don't know" when the context has no answer
- Rate limiting to protect the API quota
- Falls back to another Gemini model when one is unavailable

## Tech stack
Django REST Framework, React (Vite), PostgreSQL + pgvector (Neon), fastembed (bge-small-en-v1.5), Gemini API

## How it works
1. **Upload:** text is extracted page by page, split into overlapping chunks, embedded and stored
2. **Ask:** the question is embedded and the 4 closest chunks are retrieved
3. **Answer:** those chunks and the question are sent to Gemini

## Run locally
Create a `.env` file next to `manage.py`:

```
DATABASE_URL=your_postgres_url
GEMINI_API_KEY=your_key
DJANGO_SECRET_KEY=any_long_random_string
```

Backend (Windows):

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Frontend (second terminal):

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Limitations
- Scanned (image-only) PDFs are not supported
- The embedding model works best with English
- No automated tests yet
- Free hosting is slow to wake up, and the Gemini free tier can be busy