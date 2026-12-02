from django.urls import path
from . import views

urlpatterns = [
    path("appeals", views.list_appeals, name="moderation-appeals"),
    path("appeals/mine", views.my_appeals, name="my-appeals"),
    path("appeals/<int:appeal_id>", views.appeal_details, name="appeal-details"),
    path("appeals/<int:appeal_id>/history", views.appeal_history, name="appeal-history"),
    path("appeals/<int:appeal_id>/approve", views.approve_appeal, name="approve-appeal"),
    path("appeals/<int:appeal_id>/reject", views.reject_appeal, name="reject-appeal"),
    path("reports", views.list_reports, name="moderation-reports"),
    path("reports/<int:report_id>", views.get_report_details, name="moderation-report-details"),
    path("reports/<int:report_id>/confirm", views.confirm_report, name="moderation-confirm-report"),
    path("reports/<int:report_id>/deny", views.deny_report, name="moderation-deny-report"),
    path("reports/<int:report_id>/appeal", views.appeal_report, name="moderation-appeal-report"),
    path("users/<int:user_id>/ban", views.ban_user, name="moderation-ban-user"),
    path("users/<int:user_id>/unban", views.unban_user, name="moderation-unban-user"),
    path("moderation/users", views.moderation_users, name="moderation-users"),
]