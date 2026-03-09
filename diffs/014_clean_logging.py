DIFF = """\
diff --git a/logger.py b/logger.py
index 5a6b7c8..9d0e1f2 100644
--- a/logger.py
+++ b/logger.py
@@ -1,8 +1,20 @@
 import logging
+import sys


-def setup_logger(name: str) -> logging.Logger:
+def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
+    \"\"\"Configure and return a logger with stdout handler and standard format.\"\"\"
     logger = logging.getLogger(name)
-    logger.setLevel(logging.INFO)
+    logger.setLevel(level)
+
+    if not logger.handlers:
+        handler = logging.StreamHandler(sys.stdout)
+        handler.setLevel(level)
+        formatter = logging.Formatter(
+            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
+        )
+        handler.setFormatter(formatter)
+        logger.addHandler(handler)
+
     return logger

diff --git a/tests/test_logger.py b/tests/test_logger.py
new file mode 100644
index 0000000..1a2b3c4
--- /dev/null
+++ b/tests/test_logger.py
@@ -0,0 +1,22 @@
+import logging
+from logger import setup_logger
+
+
+def test_setup_logger_returns_logger():
+    logger = setup_logger("test")
+    assert isinstance(logger, logging.Logger)
+    assert logger.name == "test"
+
+
+def test_setup_logger_default_level():
+    logger = setup_logger("test_default")
+    assert logger.level == logging.INFO
+
+
+def test_setup_logger_custom_level():
+    logger = setup_logger("test_custom", level=logging.DEBUG)
+    assert logger.level == logging.DEBUG
+
+
+def test_setup_logger_no_duplicate_handlers():
+    logger1 = setup_logger("test_dup")
+    logger2 = setup_logger("test_dup")
+    assert len(logger2.handlers) == 1
"""

GROUND_TRUTH = {
    "issues": [],
    "is_clean": True,
}
