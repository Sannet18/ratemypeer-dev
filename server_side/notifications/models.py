from django.db import models
from django.conf import settings
from django.utils import timezone


class Notification(models.Model):
    id = models.BigAutoField(primary_key=True)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.DO_NOTHING,
        related_name="notifications"
    )

    type = models.TextField()
    message = models.TextField()

    report = models.ForeignKey(
        "reviews.Report",
        on_delete=models.DO_NOTHING,
        null=True,
        blank=True
    )

    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "notifications"

    def __str__(self):
        return f"Notification {self.id} for user {self.user_id}"