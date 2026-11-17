from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from notifications import views
from notifications.services import create_notification, notify_moderators


class NotificationTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SimpleNamespace(id=7, is_authenticated=True, status="active")

    def request(self, method, path, view, **kwargs):
        req = getattr(self.factory, method)(path, format="json")
        force_authenticate(req, user=self.user)
        return view(req, **kwargs)

    @patch("notifications.views.Notification.objects.filter")
    def test_list_only_own_notifications(self, filtered):
        item = SimpleNamespace(id=43, type="appeal_submitted", message="New appeal",
                               report_id=4, read=False, created_at=datetime.now(timezone.utc))
        filtered.return_value.order_by.return_value = [item]
        response = self.request("get", "/api/notifications", views.list_notifications)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["reportId"], "4")
        filtered.assert_called_once_with(user_id=7)

    @patch("notifications.views.Notification.objects.filter")
    def test_mark_as_read(self, filtered):
        item = SimpleNamespace(id=43, type="appeal_submitted", message="New appeal",
                               report_id=4, read=False, created_at=datetime.now(timezone.utc),
                               save=Mock())
        filtered.return_value.first.return_value = item
        response = self.request("patch", "/api/notifications/43/read",
                                views.mark_notification_read, notification_id=43)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["read"])
        item.save.assert_called_once_with(update_fields=["read"])
        filtered.assert_called_once_with(id=43, user_id=7)

    @patch("notifications.views.Notification.objects.filter")
    def test_other_users_notification_is_not_accessible(self, filtered):
        filtered.return_value.first.return_value = None
        response = self.request("patch", "/api/notifications/43/read",
                                views.mark_notification_read, notification_id=43)
        self.assertEqual(response.status_code, 404)

    def test_unauthenticated_list_is_rejected(self):
        response = views.list_notifications(self.factory.get("/api/notifications"))
        self.assertIn(response.status_code, (401, 403))

    @patch("notifications.services.Notification.objects.create")
    def test_create_notification(self, create):
        create_notification(7, "report_denied", "Denied", report_id=6)
        create.assert_called_once_with(user_id=7, type="report_denied",
                                       message="Denied", report_id=6, read=False)

    @patch("notifications.services.Notification.objects.create")
    def test_missing_recipient_does_not_create_notification(self, create):
        self.assertIsNone(create_notification(None, "report_denied", "Denied"))
        create.assert_not_called()

    @patch("notifications.services.create_notification")
    @patch("notifications.services.get_user_model")
    def test_notify_only_active_moderators(self, get_user_model, create):
        manager = get_user_model.return_value.objects
        manager.filter.return_value = [SimpleNamespace(id=1), SimpleNamespace(id=7)]
        notify_moderators("appeal_submitted", "New appeal", report_id=4)
        manager.filter.assert_called_once_with(role="moderator", status="active")
        self.assertEqual(create.call_count, 2)
        self.assertEqual({call.kwargs["user_id"] for call in create.call_args_list}, {1, 7})
