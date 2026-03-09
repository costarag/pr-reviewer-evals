DIFF = """\
diff --git a/scheduler.py b/scheduler.py
index 2a3b4c5..6d7e8f9 100644
--- a/scheduler.py
+++ b/scheduler.py
@@ -1,5 +1,7 @@
 import threading
 import time
+import logging
+from typing import Any

 logger = logging.getLogger(__name__)

@@ -8,3 +10,27 @@ class TaskScheduler:
     def __init__(self):
         self.running = False
+        self.results = []
+        self.errors = []
+
+    def _run_task(self, task_fn, task_id: str) -> None:
+        \"\"\"Execute a single task and collect result.\"\"\"
+        try:
+            result = task_fn()
+            self.results.append({"task_id": task_id, "result": result})
+            logger.info(f"Task {task_id} completed")
+        except Exception as e:
+            self.errors.append({"task_id": task_id, "error": str(e)})
+            logger.error(f"Task {task_id} failed: {e}")
+
+    def run_parallel(self, tasks: dict[str, Any]) -> dict:
+        \"\"\"Run multiple tasks in parallel and collect results.\"\"\"
+        self.results = []
+        self.errors = []
+        threads = []
+        for task_id, task_fn in tasks.items():
+            t = threading.Thread(target=self._run_task, args=(task_fn, task_id))
+            threads.append(t)
+            t.start()
+        for t in threads:
+            t.join()
+        return {"results": self.results, "errors": self.errors}
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "Race condition on shared mutable state. Multiple threads append to self.results and self.errors lists concurrently without any synchronization (lock/mutex). Python lists are not thread-safe for concurrent appends — this can cause lost updates or corrupted state. Needs a threading.Lock around list modifications.",
            "category": "concurrency",
            "severity": "high",
            "location": "_run_task method, self.results.append and self.errors.append",
        }
    ],
    "is_clean": False,
}
