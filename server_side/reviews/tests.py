from types import SimpleNamespace
from unittest.mock import patch, Mock
from contextlib import nullcontext

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from reviews import views
from reviews.serializers import ReviewInputSerializer


class ReviewTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()
        self.user = SimpleNamespace(id=4, is_authenticated=True, status="active",
                                    email_verified_at="verified")

    def post(self, path, view, data, **kwargs):
        req = self.factory.post(path, data, format="json")
        force_authenticate(req, user=self.user)
        return view(req, **kwargs)

    def test_unknown_snake_case_field_is_rejected(self):
        serializer = ReviewInputSerializer(data={
            "reviewee_id": 9, "rating": 5, "keywords": [], "message": "Great"
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("reviewee_id", serializer.errors)

    @patch("reviews.serializers.AllowedKeyword.objects.filter")
    def test_camel_case_field_is_accepted(self, keywords):
        keywords.return_value.values_list.return_value = []
        serializer = ReviewInputSerializer(data={
            "revieweeId": 9, "rating": 5, "keywords": [], "message": "Great"
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["reviewee_id"], 9)

    def test_invalid_rating_rejected(self):
        serializer = ReviewInputSerializer(data={
            "revieweeId": 9, "rating": 6, "keywords": [], "message": "Great"
        })
        self.assertFalse(serializer.is_valid())
        self.assertIn("rating", serializer.errors)

    @patch("reviews.views.User.objects.filter")
    def test_self_review_rejected(self, users):
        response = self.post("/api/review", views.create_review, {
            "revieweeId": 4, "rating": 5, "keywords": [], "message": "Great"
        })
        self.assertEqual(response.status_code, 400)
        users.assert_not_called()

    @patch("reviews.views.Review.objects.filter")
    def test_report_missing_review(self, reviews):
        reviews.return_value.first.return_value = None
        response = self.post("/api/review/999/reports", views.report_review,
                             {"reason": "Spam"}, review_id=999)
        self.assertEqual(response.status_code, 404)

    @patch("reviews.views.Review.objects.filter")
    def test_report_requires_reason(self, reviews):
        reviews.return_value.first.return_value = SimpleNamespace(id=5)
        response = self.post("/api/review/5/reports", views.report_review,
                             {"reason": " "}, review_id=5)
        self.assertEqual(response.status_code, 400)

    @patch("reviews.views.Report.objects.filter")
    @patch("reviews.views.Review.objects.filter")
    def test_duplicate_report_rejected(self, reviews, reports):
        reviews.return_value.first.return_value = SimpleNamespace(id=5)
        reports.return_value.exists.return_value = True
        response = self.post("/api/review/5/reports", views.report_review,
                             {"reason": "Spam"}, review_id=5)
        self.assertEqual(response.status_code, 409)

    # @patch("reviews.views.transaction.atomic", return_value=nullcontext())
    # @patch("reviews.views.notify_moderators")
    # @patch("reviews.views.Report.objects.create")
    # @patch("reviews.views.Report.objects.filter")
    # @patch("reviews.views.Review.objects.filter")
    # def test_report_creation_notifies_moderators(self, reviews, reports, create, notify, atomic):
    #     reviews.return_value.first.return_value = SimpleNamespace(id=5)
    #     reports.return_value.exists.return_value = False
    #     create.return_value = SimpleNamespace(
    #         id=8, review_id=5, reported_user_id=None, reporter_id=4,
    #         reason="Spam", status="pending", moderator_reasoning=None
    #     )
    #     response = self.post("/api/review/5/reports", views.report_review,
    #                          {"reason": "Spam"}, review_id=5)
    #     self.assertEqual(response.status_code, 201)
    #     notify.assert_called_once_with(
    #         notification_type="report_submitted",
    #         message="A new review report #8 requires moderation.",
    #         report_id=8
    #     )

    @patch("reviews.views.transaction.atomic", return_value=nullcontext())
    @patch("reviews.views.notify_moderators")
    @patch("reviews.views.ReportAppeal.objects.filter")
    @patch("reviews.views.Report.objects.create")
    @patch("reviews.views.Report.objects.filter")
    @patch("reviews.views.Review.objects.filter")
    def test_report_creation_notifies_moderators(
        self, reviews, reports, create, appeals, notify, atomic
    ):
        reviews.return_value.first.return_value = SimpleNamespace(id=5)
        reports.return_value.exists.return_value = False

        create.return_value = SimpleNamespace(
            id=8,
            review_id=5,
            reported_user_id=None,
            reporter_id=4,
            reason="Spam",
            status="pending",
            moderator_reasoning=None
        )

        appeals.return_value.exists.return_value = False

        response = self.post(
            "/api/review/5/reports",
            views.report_review,
            {"reason": "Spam"},
            review_id=5
        )

        self.assertEqual(response.status_code, 201)

        notify.assert_called_once_with(
            notification_type="report_submitted",
            message="A new review report #8 requires moderation.",
            report_id=8
        )