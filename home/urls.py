from django.urls import path
from .views import LoginView, AuthView, HelloView, ProductListCreateView, ProductDetailView

urlpatterns = [
    path("login/", LoginView.as_view()),
    path("auth/", AuthView.as_view()),
    path("hello/", HelloView.as_view()),
    path("products/", ProductListCreateView.as_view()),
    path("products/<int:pk>/", ProductDetailView.as_view()),
]
