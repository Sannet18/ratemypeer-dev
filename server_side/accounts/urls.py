from django.urls import path
from . import views

urlpatterns = [
    path("user", views.user_endpoint, name="user"),
    path("user/login", views.login_user, name="login"),
    path("user/logout", views.logout_user, name="logout"),
    path("verify-email", views.verify_email, name="verify-email"),
    path("verify-email/resend", views.resend_verification, name="resend-verification"),
    path("users", views.list_users, name="users"),
    path("recovery", views.recovery, name="recovery"),
    path("recovery/reset", views.reset_password, name="reset-password"),
    path(
        "user/password-change/<str:token>",
        views.password_change_action,
        name="password-change-action"
    ),
]
