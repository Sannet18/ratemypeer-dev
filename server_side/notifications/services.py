from django.contrib.auth import get_user_model

from .models import Notification


def create_notification(user_id, notification_type, message, report_id=None):
    if user_id is None:
        return None

    return Notification.objects.create(
        user_id=user_id,
        type=notification_type,
        message=message,
        report_id=report_id,
        read=False
    )


def notify_moderators(notification_type, message, report_id=None):
    User = get_user_model()

    moderators = User.objects.filter(
        role="moderator",
        status="active"
    )

    for moderator in moderators:
        create_notification(
            user_id=moderator.id,
            notification_type=notification_type,
            message=message,
            report_id=report_id
        )