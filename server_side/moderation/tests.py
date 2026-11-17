from contextlib import nullcontext
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from moderation import views


class ModerationTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.moderator = SimpleNamespace(id=7, role="moderator",
                                         status="active", is_authenticated=True)
        self.regular = SimpleNamespace(id=4, role="user",
                                       status="active", is_authenticated=True)

    def post(self, url, view, data, user=None, **kwargs):
        req = self.factory.post(url, data, format="json")
        force_authenticate(req, user=user or self.moderator)
        return view(req, **kwargs)

    def test_non_moderator_cannot_confirm(self):
        response = self.post("/api/reports/5/confirm", views.confirm_report,
                             {"reasoning": "Valid"}, user=self.regular, report_id=5)
        self.assertEqual(response.status_code, 403)

    def test_non_moderator_cannot_deny(self):
        response = self.post("/api/reports/5/deny", views.deny_report,
                             {"reasoning": "Invalid"}, user=self.regular, report_id=5)
        self.assertEqual(response.status_code, 403)

    def test_confirmation_requires_reasoning(self):
        response = self.post("/api/reports/5/confirm", views.confirm_report,
                             {"reasoning": " "}, report_id=5)
        self.assertEqual(response.status_code, 400)

    def test_denial_requires_reasoning(self):
        response = self.post("/api/reports/5/deny", views.deny_report,
                             {}, report_id=5)
        self.assertEqual(response.status_code, 400)

    def test_non_moderator_cannot_ban(self):
        response = self.post("/api/users/4/ban", views.ban_user,
                             {"reason": "Violation"}, user=self.regular, user_id=4)
        self.assertEqual(response.status_code, 403)

    def test_non_moderator_cannot_unban(self):
        response = self.post("/api/users/4/unban", views.unban_user,
                             {}, user=self.regular, user_id=4)
        self.assertEqual(response.status_code, 403)

    @patch("moderation.views.transaction.atomic", return_value=nullcontext())
    @patch("moderation.views.Report.objects.select_for_update")
    def test_pending_report_cannot_be_appealed(self, select, atomic):
        select.return_value.get.return_value = SimpleNamespace(id=5, status="pending")
        response = self.post("/api/reports/5/appeal", views.appeal_report,
                             {"message": "Please reconsider"}, user=self.regular, report_id=5)
        self.assertEqual(response.status_code, 409)

    @patch("moderation.views.transaction.atomic", return_value=nullcontext())
    @patch("moderation.views.ReportAppeal.objects.filter")
    @patch("moderation.views.Review.objects.get")
    @patch("moderation.views.Report.objects.select_for_update")
    def test_duplicate_appeal_rejected(self, select, review_get, appeals, atomic):
        select.return_value.get.return_value = SimpleNamespace(
            id=5, status="confirmed", review_id=10)
        review_get.return_value = SimpleNamespace(id=10, reviewer_id=4)
        appeals.return_value.exists.return_value = True
        response = self.post("/api/reports/5/appeal", views.appeal_report,
                             {"message": "Please reconsider"}, user=self.regular, report_id=5)
        self.assertEqual(response.status_code, 409)

    @patch("moderation.views.transaction.atomic", return_value=nullcontext())
    @patch("moderation.views.notify_moderators")
    @patch("moderation.views.ReportAppeal.objects.create")
    @patch("moderation.views.ReportAppeal.objects.filter")
    @patch("moderation.views.Review.objects.get")
    @patch("moderation.views.Report.objects.select_for_update")
    def test_valid_appeal_notifies_moderators(self, select, review_get, appeals, create,
                                               notify, atomic):
        select.return_value.get.return_value = SimpleNamespace(
            id=5, status="confirmed", review_id=10)
        review_get.return_value = SimpleNamespace(id=10, reviewer_id=4)
        appeals.return_value.exists.return_value = False
        create.return_value = SimpleNamespace(
            id=12, report_id=5, appellant_id=4,
            message="Please reconsider", created_at=datetime.now(timezone.utc))
        response = self.post("/api/reports/5/appeal", views.appeal_report,
                             {"message": "Please reconsider"}, user=self.regular, report_id=5)
        self.assertEqual(response.status_code, 201)
        notify.assert_called_once_with(
            notification_type="appeal_submitted",
            message="A new appeal for report #5 requires review.",
            report_id=5
        )
