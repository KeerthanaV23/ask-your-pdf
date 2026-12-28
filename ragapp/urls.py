from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView
from documents.views import Ask, Register, Search, UploadDocument

urlpatterns = [
    path("api/token/", TokenObtainPairView.as_view()),
    path("api/register/", Register.as_view()),
    path("api/documents/", UploadDocument.as_view()),
    path("api/search/", Search.as_view()),
    path("api/ask/", Ask.as_view()),
]