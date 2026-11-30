from django.urls import path
from . import views


urlpatterns = [
    path('reviews', views.get_reviews),
    path('review', views.create_review),
    path('review/<int:review_id>', views.review_detail),
    path('reviews/<int:review_id>/history', views.review_history),
    path('review/<int:review_id>/reports', views.report_review),
    path('users/<int:user_id>/reports', views.report_user),
    path('keywords', views.get_keywords),
]