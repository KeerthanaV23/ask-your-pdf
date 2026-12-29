from fastembed import TextEmbedding

model = TextEmbedding("BAAI/bge-small-en-v1.5")

def make_chunks(texts, size=120, overlap=25):
    for page, text in enumerate(texts, 1):
        words = text.split()
        for start in range(0, len(words), size - overlap):
            piece = " ".join(words[start:start + size])
            if piece:
                yield page, piece
def embed(texts):
    return list(model.embed(texts))
def embed_query(question):
    return next(iter(model.query_embed(question)))
from google import genai

MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.8-flash"]

def answer(question, chunks):
    context = "\n\n".join(f"[page {c.page_number}] {c.text}" for c in chunks)
    prompt = (
        "Answer only from the context below and cite pages like [page 1]. "
        "If the answer is not there, say 'I don't know'.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    with genai.Client() as client:
        for model in MODELS:
            try:
                return client.models.generate_content(model=model, contents=prompt).text
            except Exception as e:
                print(f"{model} failed: {e}")
                if model == MODELS[-1]:
                    raise