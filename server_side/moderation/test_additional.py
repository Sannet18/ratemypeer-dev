from contextlib import nullcontext
from datetime import datetime,timezone
from types import SimpleNamespace
from unittest.mock import Mock,patch
from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory,force_authenticate
from moderation import views

class ModerationAdditionalTests(SimpleTestCase):
    def setUp(self):
        self.factory=APIRequestFactory()
        self.moderator=SimpleNamespace(id=7,role='moderator',status='active',is_authenticated=True)
        self.regular=SimpleNamespace(id=4,role='user',status='active',is_authenticated=True)
    def post(self,view,path,data=None,user=None,**kwargs):
        req=self.factory.post(path,data or {},format='json')
        force_authenticate(req,user=user or self.moderator)
        return view(req,**kwargs)
    def report(self):
        now=datetime.now(timezone.utc)
        return SimpleNamespace(id=5,reporter_id=4,review_id=None,reported_user_id=9,reason='Spam',status='pending',moderator_id=None,moderator_reasoning=None,resolved_at=None,created_at=now,save=Mock())

    @patch('moderation.views.transaction.atomic',return_value=nullcontext())
    @patch('moderation.views.ReportAppeal.objects.filter')
    @patch('moderation.views.create_notification')
    @patch('moderation.views.Report.objects.select_for_update')
    def test_confirm_account_report(self,select,notify,appeals,atomic):
        report=self.report();select.return_value.get.return_value=report
        appeals.return_value.exists.return_value=False
        response=self.post(views.confirm_report,'/api/reports/5/confirm',{'reasoning':' Valid violation '},report_id=5)
        self.assertEqual(response.status_code,200)
        self.assertEqual(report.status,'confirmed')
        self.assertEqual(report.moderator_id,7)
        self.assertEqual(report.moderator_reasoning,'Valid violation')
        self.assertEqual(notify.call_count,2)
        report.save.assert_called_once()

    @patch('moderation.views.transaction.atomic',return_value=nullcontext())
    @patch('moderation.views.ReportAppeal.objects.filter')
    @patch('moderation.views.create_notification')
    @patch('moderation.views.Report.objects.select_for_update')
    def test_deny_report(self,select,notify,appeals,atomic):
        report=self.report();select.return_value.get.return_value=report
        appeals.return_value.exists.return_value=False
        response=self.post(views.deny_report,'/api/reports/5/deny',{'reasoning':'Not a violation'},report_id=5)
        self.assertEqual(response.status_code,200)
        self.assertEqual(report.status,'denied')
        notify.assert_called_once()
        report.save.assert_called_once()

    @patch('moderation.views.transaction.atomic',return_value=nullcontext())
    @patch('moderation.views.get_confirmed_violations',return_value=0)
    @patch('moderation.views.Token.objects.filter')
    @patch('moderation.views.create_notification')
    @patch('moderation.views.User.objects.select_for_update')
    def test_ban_user_and_revoke_token(self,select,notify,tokens,violations,atomic):
        user=SimpleNamespace(id=9,role='user',status='active',ban_reason=None,save=Mock())
        select.return_value.get.return_value=user
        response=self.post(views.ban_user,'/api/users/9/ban',{'reason':'Harassment'},user_id=9)
        self.assertEqual(response.status_code,200)
        self.assertEqual(user.status,'banned')
        self.assertEqual(user.ban_reason,'Harassment')
        notify.assert_called_once()
        tokens.return_value.delete.assert_called_once()

    @patch('moderation.views.transaction.atomic',return_value=nullcontext())
    @patch('moderation.views.create_notification')
    @patch('moderation.views.User.objects.select_for_update')
    def test_unban_user(self,select,notify,atomic):
        user=SimpleNamespace(id=9,role='user',status='banned',ban_reason='Harassment',save=Mock())
        select.return_value.get.return_value=user
        response=self.post(views.unban_user,'/api/users/9/unban',{},user_id=9)
        self.assertEqual(response.status_code,200)
        self.assertEqual(user.status,'active')
        self.assertIsNone(user.ban_reason)
        notify.assert_called_once()

    @patch('moderation.views.transaction.atomic',return_value=nullcontext())
    @patch('moderation.views.Report.objects.select_for_update')
    def test_appeal_by_unaffected_user_rejected(self,select,atomic):
        report=self.report();report.status='confirmed';report.reported_user_id=9
        select.return_value.get.return_value=report
        response=self.post(views.appeal_report,'/api/reports/5/appeal',{'message':'Reconsider'},user=self.regular,report_id=5)
        self.assertEqual(response.status_code,403)

    def test_appeal_without_message_rejected(self):
        response=self.post(views.appeal_report,'/api/reports/5/appeal',{'message':' '},user=self.regular,report_id=5)
        self.assertEqual(response.status_code,400)

    @patch('moderation.views.transaction.atomic',return_value=nullcontext())
    @patch('moderation.views.ReportAppeal.objects.filter')
    @patch('moderation.views.Report.objects.select_for_update')
    def test_account_appeal_duplicate_rejected(self,select,appeals,atomic):
        report=self.report();report.status='confirmed';report.reported_user_id=4
        select.return_value.get.return_value=report
        appeals.return_value.exists.return_value=True
        response=self.post(views.appeal_report,'/api/reports/5/appeal',{'message':'Reconsider'},user=self.regular,report_id=5)
        self.assertEqual(response.status_code,409)

    @patch('moderation.views.transaction.atomic',return_value=nullcontext())
    @patch('moderation.views.notify_moderators')
    @patch('moderation.views.ReportAppeal.objects.create')
    @patch('moderation.views.ReportAppeal.objects.filter')
    @patch('moderation.views.Report.objects.select_for_update')
    def test_account_appeal_submission_notifies_moderators(self,select,appeals,create,notify,atomic):
        report=self.report();report.status='confirmed';report.reported_user_id=4
        select.return_value.get.return_value=report
        appeals.return_value.exists.return_value=False
        create.return_value=SimpleNamespace(id=12,report_id=5,appellant_id=4,message='Reconsider',created_at=datetime.now(timezone.utc))
        response=self.post(views.appeal_report,'/api/reports/5/appeal',{'message':'Reconsider'},user=self.regular,report_id=5)
        self.assertEqual(response.status_code,201)
        notify.assert_called_once_with(notification_type='appeal_submitted',message='A new appeal for report #5 requires review.',report_id=5)
