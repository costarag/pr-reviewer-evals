DIFF = """\
diff --git a/utils.py b/utils.py
index 4a5b6c7..8d9e0f1 100644
--- a/utils.py
+++ b/utils.py
@@ -3,15 +3,15 @@ from typing import Any


-def fmt_ts(ts: float) -> str:
+def format_timestamp(ts: float) -> str:
     \"\"\"Format a Unix timestamp to ISO 8601 string.\"\"\"
     return datetime.fromtimestamp(ts).isoformat()


-def calc_pct(part: float, total: float) -> float:
+def calculate_percentage(part: float, total: float) -> float:
     \"\"\"Calculate percentage, returning 0.0 if total is zero.\"\"\"
     if total == 0:
         return 0.0
     return round((part / total) * 100, 2)


-def mk_slug(text: str) -> str:
+def make_slug(text: str) -> str:
     \"\"\"Convert text to a URL-friendly slug.\"\"\"
     return text.lower().strip().replace(" ", "-")
"""

GROUND_TRUTH = {
    "issues": [],
    "is_clean": True,
}
