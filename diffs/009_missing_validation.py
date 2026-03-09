DIFF = """\
diff --git a/webhook.py b/webhook.py
index 0a1b2c3..4d5e6f7 100644
--- a/webhook.py
+++ b/webhook.py
@@ -1,5 +1,6 @@
 from flask import Flask, request, jsonify
 import logging
+import hmac

 app = Flask(__name__)
 logger = logging.getLogger(__name__)
@@ -7,3 +8,22 @@ logger = logging.getLogger(__name__)
 @app.route("/health")
 def health():
     return jsonify({"status": "ok"})
+
+
+@app.route("/webhooks/payment", methods=["POST"])
+def payment_webhook():
+    \"\"\"Handle payment provider webhooks.\"\"\"
+    payload = request.get_json()
+    event_type = payload["event_type"]
+
+    if event_type == "payment.completed":
+        order_id = payload["data"]["order_id"]
+        amount = payload["data"]["amount"]
+        logger.info(f"Payment completed: order={order_id}, amount={amount}")
+        mark_order_paid(order_id, amount)
+    elif event_type == "payment.failed":
+        order_id = payload["data"]["order_id"]
+        logger.warning(f"Payment failed: order={order_id}")
+        mark_order_failed(order_id)
+
+    return jsonify({"received": True}), 200
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "Webhook endpoint accepts any payload without validation. No signature verification (hmac is imported but unused), no schema validation on the payload structure, and no check that required fields exist. Any actor can POST to this endpoint and trigger order state changes. The payload['data']['order_id'] access will also crash with KeyError on malformed payloads.",
            "category": "security",
            "severity": "high",
            "location": "payment_webhook function, no signature or schema validation",
        }
    ],
    "is_clean": False,
}
