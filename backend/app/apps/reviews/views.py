from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from app.apps.reviews.models import Review
from app.apps.reviews.serializers import ReviewSerializer, CreditHistorySerializer
from app.utils.credit import (
    get_user_credit,
    get_positive_rate,
    calculate_credit_level,
    record_credit_change,
    get_credit_history,
)
from app.constants.enums import CREDIT_LEVEL_CONFIG, CREDIT_LEVELS


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer

    def perform_create(self, serializer):
        reviewee_id = serializer.validated_data.get("reviewee_id")

        old_rate, _, _ = get_positive_rate(reviewee_id)
        old_level = calculate_credit_level(old_rate)

        instance = serializer.save()

        new_rate, _, _ = get_positive_rate(reviewee_id)
        new_level = calculate_credit_level(new_rate)

        record_credit_change(
            user_id=reviewee_id,
            old_level=old_level,
            new_level=new_level,
            positive_rate=new_rate,
            trigger_review_id=instance.id,
        )
        return instance

    @action(detail=False, methods=["get"])
    def credit(self, request):
        user_id = request.query_params.get("user_id")
        if not user_id:
            return Response({"error": "user_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user_id_int = int(user_id)
        except (ValueError, TypeError):
            return Response({"error": "invalid user_id"}, status=status.HTTP_400_BAD_REQUEST)
        credit_info = get_user_credit(user_id_int)
        return Response(credit_info)

    @action(detail=False, methods=["get"])
    def credit_levels(self, request):
        levels = []
        for level in CREDIT_LEVELS:
            cfg = CREDIT_LEVEL_CONFIG[level]
            levels.append({
                "level": level,
                "description": cfg["description"],
                "priority": cfg["priority"],
                "min_positive_rate": cfg["min_rate"],
            })
        return Response(levels)

    @action(detail=False, methods=["get"])
    def credit_history(self, request):
        user_id = request.query_params.get("user_id")
        if not user_id:
            return Response({"error": "user_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user_id_int = int(user_id)
        except (ValueError, TypeError):
            return Response({"error": "invalid user_id"}, status=status.HTTP_400_BAD_REQUEST)
        limit = int(request.query_params.get("limit", 50))
        history = get_credit_history(user_id_int, limit=limit)
        return Response({
            "user_id": user_id_int,
            "count": len(history),
            "history": history,
        })

    @action(detail=False, methods=["get"])
    def seller_center(self, request):
        user_id = request.query_params.get("user_id")
        if not user_id:
            return Response({"error": "user_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user_id_int = int(user_id)
        except (ValueError, TypeError):
            return Response({"error": "invalid user_id"}, status=status.HTTP_400_BAD_REQUEST)

        credit_info = get_user_credit(user_id_int)
        history = get_credit_history(user_id_int, limit=10)
        received_reviews = Review.objects.filter(reviewee_id=user_id_int).order_by("-created_at")[:10]
        reviews_data = ReviewSerializer(received_reviews, many=True).data

        return Response({
            "user_id": user_id_int,
            "credit": credit_info,
            "credit_history": history,
            "recent_reviews": reviews_data,
        })
