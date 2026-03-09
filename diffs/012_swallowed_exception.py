DIFF = """\
diff --git a/metrics.py b/metrics.py
index 3a4b5c6..7d8e9f0 100644
--- a/metrics.py
+++ b/metrics.py
@@ -1,4 +1,5 @@
 import time
+import logging
 from dataclasses import dataclass, field

 logger = logging.getLogger(__name__)
@@ -10,3 +11,25 @@ class MetricsCollector:
     def __init__(self):
         self.metrics: dict = {}
+        self._flush_interval = 60
+
+    def record(self, name: str, value: float) -> None:
+        \"\"\"Record a metric value.\"\"\"
+        if name not in self.metrics:
+            self.metrics[name] = []
+        self.metrics[name].append({"value": value, "timestamp": time.time()})
+
+    def flush_to_backend(self, backend_url: str) -> None:
+        \"\"\"Send collected metrics to the monitoring backend.\"\"\"
+        import requests
+        for name, values in self.metrics.items():
+            try:
+                requests.post(
+                    f"{backend_url}/api/metrics",
+                    json={"metric": name, "values": values},
+                    timeout=5,
+                )
+            except Exception:
+                pass
+        self.metrics = {}
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "Exception is silently swallowed with 'except Exception: pass'. When the metrics flush to the backend fails, the error is completely hidden — no logging, no re-raising, no alerting. Metrics data is then cleared regardless of whether the flush succeeded, causing silent data loss. This makes production debugging nearly impossible.",
            "category": "observability",
            "severity": "medium",
            "location": "flush_to_backend method, except Exception: pass",
        }
    ],
    "is_clean": False,
}
