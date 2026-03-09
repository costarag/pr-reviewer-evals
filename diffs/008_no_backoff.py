DIFF = """\
diff --git a/retry.py b/retry.py
index 9a0b1c2..3d4e5f6 100644
--- a/retry.py
+++ b/retry.py
@@ -1,4 +1,5 @@
 import time
+import logging
 import requests

 logger = logging.getLogger(__name__)
@@ -6,3 +7,18 @@ logger = logging.getLogger(__name__)

 def fetch_data(url: str) -> dict:
     return requests.get(url).json()
+
+
+def fetch_with_retry(url: str, max_retries: int = 5) -> dict:
+    \"\"\"Fetch data with retry logic.\"\"\"
+    last_error = None
+    for attempt in range(max_retries):
+        try:
+            response = requests.get(url, timeout=10)
+            response.raise_for_status()
+            return response.json()
+        except requests.RequestException as e:
+            last_error = e
+            logger.warning(f"Attempt {attempt + 1} failed: {e}")
+            time.sleep(1)
+    raise last_error
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "Retry logic uses a constant 1-second delay between attempts instead of exponential backoff. With 5 retries all hitting a struggling service at fixed intervals, this hammers the downstream service and is unlikely to succeed if the issue is transient load. Should use exponential backoff (e.g., 2^attempt seconds) with optional jitter.",
            "category": "reliability",
            "severity": "medium",
            "location": "fetch_with_retry function, time.sleep(1) in retry loop",
        }
    ],
    "is_clean": False,
}
