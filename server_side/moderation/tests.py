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

    def get(self, url, view, user=None, **kwargs):
        req = self.factory.get(url)
        force_authenticate(req, user=user or self.moderator)
        return view(req, **kwargs)

    def test_non_moderator_cannot_list_users(self):
        response = self.get("/api/moderation/users", views.moderation_users, user=self.regular)
        self.assertEqual(response.status_code, 403)

    def test_banned_moderator_cannot_list_users(self):
        banned_mod = SimpleNamespace(id=8, role="moderator", status="banned", is_authenticated=True)
        response = self.get("/api/moderation/users", views.moderation_users, user=banned_mod)
        self.assertEqual(response.status_code, 403)

    def test_list_users_rejects_invalid_status(self):
        response = self.get("/api/moderation/users?status=deleted", views.moderation_users)
        self.assertEqual(response.status_code, 400)

    def test_list_users_rejects_invalid_pagination(self):
        for query in ("limit=0", "limit=101", "skip=-1", "limit=abc"):
            response = self.get(f"/api/moderation/users?{query}", views.moderation_users)
            self.assertEqual(response.status_code, 400, query)

    @patch("moderation.views.get_confirmed_violations")
    @patch("moderation.views.User.objects")
    def test_list_users_returns_violations_and_ban_status(self, users_manager, violations):
        banned = SimpleNamespace(id=3, first_name="Gone", last_name="Away", username="gone",
                                 email="gone@eagles.bridgewater.edu", role="user",
                                 status="banned", ban_reason="Spam")
        active = SimpleNamespace(id=4, first_name="Sam", last_name="Lee", username="samlee",
                                 email="slee@eagles.bridgewater.edu", role="user",
                                 status="active", ban_reason=None)
        qs = Mock()
        users_manager.all.return_value = qs
        qs.filter.return_value = qs
        qs.count.return_value = 2
        qs.order_by.return_value = [banned, active]
        violations.side_effect = lambda user_id: {3: 2, 4: 0}[user_id]

        response = self.get("/api/moderation/users", views.moderation_users)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)
        first, second = response.data["results"]
        self.assertEqual(first["username"], "gone")
        self.assertEqual(first["status"], "banned")
        self.assertEqual(first["banReason"], "Spam")
        self.assertEqual(first["confirmedViolations"], 2)
        self.assertEqual(second["confirmedViolations"], 0)
        # banned users are listed first
        qs.order_by.assert_called_once_with("-status", "username", "id")

    @patch("moderation.views.get_confirmed_violations", return_value=0)
    @patch("moderation.views.User.objects")
    def test_list_users_status_filter(self, users_manager, violations):
        qs = Mock()
        users_manager.all.return_value = qs
        qs.filter.return_value = qs
        qs.count.return_value = 0
        qs.order_by.return_value = []

        response = self.get("/api/moderation/users?status=banned", views.moderation_users)

        self.assertEqual(response.status_code, 200)
        qs.filter.assert_called_once_with(status="banned")