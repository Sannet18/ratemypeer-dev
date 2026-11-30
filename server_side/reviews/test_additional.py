from contextlib import nullcontext
from datetime import datetime,timezone
from types import SimpleNamespace
from unittest.mock import Mock,patch
from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory,force_authenticate
from reviews import views

class ReviewAdditionalTests(SimpleTestCase):
    def setUp(self):
        self.factory=APIRequestFactory()
        self.user=SimpleNamespace(id=4,is_authenticated=True,status='active',email_verified_at='yes')
    def request(self,method,view,path,data=None,**kwargs):
        req=getattr(self.factory,method)(path,data or {},format='json')
        force_authenticate(req,user=self.user)
        return view(req,**kwargs)
    def review(self):
        now=datetime.now(timezone.utc)
        return SimpleNamespace(id=10,reviewee_id=9,reviewer_id=4,rating=4,keywords=[],message='Good',created_at=now,updated_at=now,edited=False,deleted_at=None,save=Mock())

    @patch('reviews.views.ReviewInputSerializer')
    @patch('reviews.views.User.objects.filter')
    @patch('reviews.views.Review.objects.create')
    def test_create_review_success(self,create,users,serializer):
        serializer.return_value.validated_data={'reviewee_id':9,'rating':5,'keywords':[],'message':'Excellent'}
        users.return_value.exists.return_value=True
        create.return_value=self.review()
        response=self.request('post',views.create_review,'/api/review',{'revieweeId':9,'rating':5,'keywords':[],'message':'Excellent'})
        self.assertEqual(response.status_code,201)
        self.assertEqual(response.data['revieweeId'],'9')
        create.assert_called_once()

    @patch('reviews.views.User.objects.filter')
    def test_get_reviews_returns_records(self,users):
        with patch('reviews.views.Review.objects.filter') as filtered:
            filtered.return_value.order_by.return_value.__getitem__.return_value=[self.review()]
            response=self.request('get',views.get_reviews,'/api/reviews')
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data[0]['id'],'10')

    @patch('reviews.views.Review.objects.filter')
    def test_delete_own_review(self,filtered):
        review=self.review();filtered.return_value.first.return_value=review
        response=self.request('delete',views.review_detail,'/api/review/10',review_id=10)
        self.assertEqual(response.status_code,204)
        self.assertIsNotNone(review.deleted_at)
        review.save.assert_called_once_with(update_fields=['deleted_at'])

    @patch('reviews.views.transaction.atomic',return_value=nullcontext())
    @patch('reviews.views.ReviewInputSerializer')
    @patch('reviews.views.Review.objects.filter')
    def test_edit_own_review(self,filtered,serializer,atomic):
        review=self.review();filtered.return_value.first.return_value=review
        serializer.return_value.validated_data={'message':'Updated'}
        response=self.request('patch',views.review_detail,'/api/review/10',{'message':'Updated'},review_id=10)
        self.assertEqual(response.status_code,200)
        self.assertEqual(review.message,'Updated')
        self.assertTrue(review.edited)
        review.save.assert_called_once()

    @patch('reviews.views.Review.objects.filter')
    def test_cannot_edit_another_users_review(self,filtered):
        review=self.review();review.reviewer_id=99;filtered.return_value.first.return_value=review
        response=self.request('patch',views.review_detail,'/api/review/10',{'message':'Changed'},review_id=10)
        self.assertEqual(response.status_code,403)
        review.save.assert_not_called()
