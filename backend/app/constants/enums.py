PRODUCT_CATEGORIES = ("digital", "clothing", "books", "home", "mother_baby", "sports")
CONDITIONS = ("new", "like_new", "good", "used")
ORDER_STATUS = ("pending_pay", "pending_ship", "shipped", "received", "completed", "refund_pending", "refunded")
NOTICE_STATUS = ("unread", "read")

CREDIT_LEVELS = ("S", "A", "B", "C", "D")

CREDIT_LEVEL_CONFIG = {
    "S": {"min_rate": 0.98, "description": "信用极好", "priority": 5},
    "A": {"min_rate": 0.90, "description": "信用优秀", "priority": 4},
    "B": {"min_rate": 0.80, "description": "信用良好", "priority": 3},
    "C": {"min_rate": 0.60, "description": "信用一般", "priority": 2},
    "D": {"min_rate": 0.00, "description": "信用较低", "priority": 1},
}
