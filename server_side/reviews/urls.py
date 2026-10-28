from django.urls import path
from . import views


urlpatterns = [
    path("", views.get_reviews, name="get_reviews"),
]