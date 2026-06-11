from rest_framework import serializers
from app.apps.products.models import Product
from app.utils.credit import get_user_credit
from app.constants.enums import CREDIT_LEVEL_CONFIG


class ProductSerializer(serializers.ModelSerializer):
    seller_credit = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = "__all__"

    def get_seller_credit(self, obj):
        credit_info = get_user_credit(obj.seller_id)
        return {
            "level": credit_info["credit_level"],
            "description": CREDIT_LEVEL_CONFIG[credit_info["credit_level"]]["description"],
            "priority": credit_info["level_priority"],
            "positive_rate": credit_info["positive_rate"],
        }
