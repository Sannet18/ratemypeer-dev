from django.db import models


class Review(models.Model):
    id = models.BigAutoField(primary_key=True)

    reviewee = models.ForeignKey(
        "accounts.User",
        on_delete=models.DO_NOTHING,
        db_column="reviewee_id",
        related_name="received_reviews"
    )

    reviewer = models.ForeignKey(
        "accounts.User",
        on_delete=models.DO_NOTHING,
        db_column="reviewer_id",
        related_name="written_reviews",
        null=True,
        blank=True
    )

    rating = models.SmallIntegerField()
    keywords = models.TextField()
    message = models.TextField()
    edited = models.BooleanField()

    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    deleted_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        managed = False
        db_table = "reviews"