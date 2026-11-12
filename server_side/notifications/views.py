from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Notification


def notification_data(notification):
    return {
        "id": str(notification.id),
        "type": notification.type,
        "message": notification.message,
        "reportId": (
            str(notification.report_id)
            if notification.report_id is not None
            else None
        ),
        "read": notification.read,
        "createdAt": notification.created_at,
    }


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_notifications(request):
    notifications = Notification.objects.filter(
        user_id=request.user.id
    ).order_by("-created_at", "-id")

    return Response(
        [notification_data(item) for item in notifications],
        status=200
    )


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def mark_notification_read(request, notification_id):
    notification = Notification.objects.filter(
        id=notification_id,
        user_id=request.user.id
    ).first()

    if notification is None:
        return Response(
            {"detail": "Notification not found."},
            status=404
        )

    notification.read = True
    notification.save(update_fields=["read"])

    return Response(
        notification_data(notification),
        status=200
    )