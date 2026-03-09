DIFF = """\
diff --git a/payment.py b/payment.py
index 2a3b4c5..6d7e8f9 100644
--- a/payment.py
+++ b/payment.py
@@ -1,8 +1,22 @@
+import stripe
 import logging

 logger = logging.getLogger(__name__)

+API_KEY = "sk-live-4eC39HqLyjWDarjtT1zdp7dc"
+
+stripe.api_key = API_KEY
+

 class PaymentProcessor:
-    pass
+    def charge(self, customer_id: str, amount_cents: int) -> dict:
+        logger.info(f"Charging customer {customer_id} for {amount_cents} cents")
+        charge = stripe.Charge.create(
+            amount=amount_cents,
+            currency="usd",
+            customer=customer_id,
+        )
+        return {
+            "charge_id": charge.id,
+            "status": charge.status,
+        }
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "Hardcoded live API secret key in source code. The Stripe secret key 'sk-live-...' is committed directly in the file instead of being loaded from environment variables or a secrets manager. This is a critical security vulnerability that exposes payment credentials.",
            "category": "security",
            "severity": "critical",
            "location": "API_KEY variable at module level",
        }
    ],
    "is_clean": False,
}
