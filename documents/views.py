import time

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from pgvector.django import CosineDistance
from pypdf import PdfReader
from pypdf.errors import PyPdfError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Chunk, Document, Page
from .rag import answer, embed, embed_query, make_chunks

class UploadDocument(APIView):
    def post(self, request):
        f = request.FILES.get("file")
        if not f or not f.name.lower().endswith(".pdf"):
            return Response({"error": "PDF file anuppunga"}, status=400)
        if f.size > 10 * 1024 * 1024:
            return Response({"error": "10 MB-kku keezha irukkanum"}, status=400)

        try:
            texts = [(p.extract_text() or "").replace("\x00", "")
                     for p in PdfReader(f).pages]
        except PyPdfError:
            return Response({"error": "PDF-a padikka mudiyala"}, status=400)

        if not any(t.strip() for t in texts):
            return Response({"error": "Text illa (scanned PDF-a irukkalaam)"}, status=400)

        f.seek(0)
        chunks = list(make_chunks(texts))
        vectors = embed([c[1] for c in chunks])

        with transaction.atomic():
            doc = Document.objects.create(owner=request.user, title=f.name[:255], file=f)
            Page.objects.bulk_create(
                [Page(document=doc, number=i, text=t) for i, t in enumerate(texts, 1)]
            )
            Chunk.objects.bulk_create(
                [Chunk(document=doc, page_number=p, text=t, embedding=v)
                 for (p, t), v in zip(chunks, vectors)]
            )

        return Response(
            {"id": doc.id, "pages": len(texts), "chunks": len(chunks)}, status=201
        )

def top_chunks(user, question, limit):
    return list(
        Chunk.objects.filter(document__owner=user)
        .annotate(distance=CosineDistance("embedding", embed_query(question)))
        .select_related("document")
        .order_by("distance")[:limit]
    )

class Search(APIView):
    def post(self, request):
        question = str(request.data.get("question", "")).strip()
        if not question:
            return Response({"error": "question anuppunga"}, status=400)

        return Response([
            {"document": c.document.title, "page": c.page_number,
             "distance": round(c.distance, 3), "text": c.text}
            for c in top_chunks(request.user, question, 3)
        ])

class Ask(APIView):
    def post(self, request):
        question = str(request.data.get("question", "")).strip()
        if not question:
            return Response({"error": "question anuppunga"}, status=400)

        t0 = time.time()
        chunks = top_chunks(request.user, question, 4)
        t1 = time.time()
        if not chunks:
            return Response({"error": "Mudhalla PDF upload pannunga"}, status=400)

        try:
            text = answer(question, chunks)
        except Exception as e:
            print("Gemini error:", e)
            return Response({"error": "AI service busy, konjam kazhichu try pannunga"}, status=503)
        print(f"Search: {t1 - t0:.1f}s | Gemini: {time.time() - t1:.1f}s")

        return Response({
            "answer": text,
            "pages": sorted({c.page_number for c in chunks}),
        })

class Register(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        user = User(username=str(request.data.get("username", "")).strip())
        password = str(request.data.get("password", ""))
        try:
            user.full_clean(exclude=["password"])
            validate_password(password, user)
        except ValidationError as e:
            return Response({"error": " ".join(e.messages)}, status=400)
        user.set_password(password)
        user.save()
        return Response({"created": True}, status=201)