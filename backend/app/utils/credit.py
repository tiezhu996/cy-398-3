from app.constants.enums import CREDIT_LEVEL_CONFIG, CREDIT_LEVELS
from app.apps.reviews.models import Review, CreditHistory


def calculate_credit_level(positive_rate: float) -> str:
    for level in CREDIT_LEVELS:
        if positive_rate >= CREDIT_LEVEL_CONFIG[level]["min_rate"]:
            return level
    return "D"


def get_positive_rate(user_id: int) -> tuple[float, int, int]:
    ratings = Review.objects.filter(reviewee_id=user_id).values_list("rating", flat=True)
    total = len(ratings)
    positive = len([score for score in ratings if score >= 4])
    rate = positive / total if total else 1
    return rate, positive, total


def get_user_credit(user_id: int) -> dict:
    rate, positive, total = get_positive_rate(user_id)
    level = calculate_credit_level(rate)
    config = CREDIT_LEVEL_CONFIG[level]
    return {
        "user_id": user_id,
        "positive_rate": rate,
        "positive_count": positive,
        "total_count": total,
        "credit_level": level,
        "level_description": config["description"],
        "level_priority": config["priority"],
    }


def record_credit_change(user_id: int, old_level: str, new_level: str, positive_rate: float, trigger_review_id: int = None):
    if old_level != new_level:
        CreditHistory.objects.create(
            user_id=user_id,
            old_level=old_level,
            new_level=new_level,
            positive_rate=positive_rate,
            trigger_review_id=trigger_review_id,
        )
        return True
    return False


def get_credit_history(user_id: int, limit: int = 50) -> list:
    histories = CreditHistory.objects.filter(user_id=user_id).order_by("-changed_at")[:limit]
    return [
        {
            "id": h.id,
            "old_level": h.old_level,
            "new_level": h.new_level,
            "old_level_desc": CREDIT_LEVEL_CONFIG.get(h.old_level, {}).get("description", ""),
            "new_level_desc": CREDIT_LEVEL_CONFIG.get(h.new_level, {}).get("description", ""),
            "positive_rate": h.positive_rate,
            "changed_at": h.changed_at.isoformat() if h.changed_at else None,
            "trigger_review_id": h.trigger_review_id,
        }
        for h in histories
    ]
