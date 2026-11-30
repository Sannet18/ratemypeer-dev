from django.urls import path
from . import views

urlpatterns = [
    path(
        "notifications",
        views.list_notifications,
        name="list-notifications"
    ),
    path(
        "notifications/<int:notification_id>/read",
        views.mark_notification_read,
        name="mark-notification-read"
    ),
]