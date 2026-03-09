DIFF = """\
diff --git a/constants.py b/constants.py
index 8a9b0c1..2d3e4f5 100644
--- a/constants.py
+++ b/constants.py
@@ -1,10 +1,18 @@
+# Pagination defaults
+DEFAULT_PAGE_SIZE = 20
+MAX_PAGE_SIZE = 100
+
+# Rate limiting
+RATE_LIMIT_WINDOW_SECONDS = 60
+RATE_LIMIT_MAX_REQUESTS = 100
+
+# Cache TTL
+CACHE_TTL_SECONDS = 300


 def paginate(items: list, page: int, per_page: int = None) -> list:
-    if per_page is None:
-        per_page = 20
-    if per_page > 100:
-        per_page = 100
+    if per_page is None:
+        per_page = DEFAULT_PAGE_SIZE
+    per_page = min(per_page, MAX_PAGE_SIZE)
     start = (page - 1) * per_page
     return items[start:start + per_page]
"""

GROUND_TRUTH = {
    "issues": [],
    "is_clean": True,
}
