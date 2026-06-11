from django.db import models


class Review(models.Model):
    order_id = models.BigIntegerField()
    reviewer_id = models.BigIntegerField()
    reviewee_id = models.BigIntegerField()
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class CreditHistory(models.Model):
    user_id = models.BigIntegerField(db_index=True)
    old_level = models.CharField(max_length=4)
    new_level = models.CharField(max_length=4)
    positive_rate = models.FloatField(default=1.0)
    trigger_review_id = models.BigIntegerField(null=True, blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]
        indexes = [
            models.Index(fields=["user_id", "-changed_at"]),
        ]
