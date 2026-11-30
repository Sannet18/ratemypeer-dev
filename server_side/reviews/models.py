from django.conf import settings
from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.utils import timezone

# Create your models here.


class Review(models.Model):
    id = models.BigAutoField(primary_key=True)
    reviewee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, related_name='received_reviews')
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, related_name='written_reviews', null=True)
    rating = models.SmallIntegerField()
    keywords = ArrayField(models.TextField(), default=list)
    message = models.TextField()
    edited = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    deleted_at = models.DateTimeField(null=True)
    class Meta:
        managed = False
        db_table = 'reviews'

class ReviewVersion(models.Model):
    id = models.BigAutoField(primary_key=True)
    review = models.ForeignKey(Review, on_delete=models.DO_NOTHING)
    rating = models.SmallIntegerField()
    keywords = ArrayField(models.TextField(), default=list)
    message = models.TextField()
    saved_at = models.DateTimeField(default=timezone.now)
    class Meta:
        managed = False
        db_table = 'review_versions'

class AllowedKeyword(models.Model):
    id = models.BigAutoField(primary_key=True)
    label = models.TextField(unique=True)
    class Meta:
        managed = False
        db_table = 'allowed_keywords'

class Report(models.Model):
    id = models.BigAutoField(primary_key=True)
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, null=True, related_name='submitted_reports')
    review = models.ForeignKey(Review, on_delete=models.DO_NOTHING, null=True)
    reported_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, null=True, related_name='received_reports')
    reason = models.TextField()
    status = models.TextField(default='pending')
    moderator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, null=True, related_name='moderated_reports')
    moderator_reasoning = models.TextField(null=True)
    resolved_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(default=timezone.now)
    class Meta:
        managed = False
        db_table = 'reports'

class ReportAppeal(models.Model):
    id = models.BigAutoField(primary_key=True)
    report = models.OneToOneField(Report, on_delete=models.DO_NOTHING)
    appellant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, null=True)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    status = models.TextField(default='pending')
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, null=True, related_name='reviewed_appeals', db_column='reviewed_by_id')
    decision_reasoning = models.TextField(null=True)
    reviewed_at = models.DateTimeField(null=True)
    class Meta:
        managed = False
        db_table = 'report_appeals'

class AppealDecision(models.Model):
    id = models.BigAutoField(primary_key=True)
    appeal = models.ForeignKey(ReportAppeal, on_delete=models.DO_NOTHING, related_name='decisions')
    moderator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.DO_NOTHING, null=True)
    decision = models.TextField()
    reasoning = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    class Meta:
        managed = False
        db_table = 'appeal_decisions' 
