DIFF = """\
diff --git a/export.py b/export.py
index 1a2b3c4..5d6e7f8 100644
--- a/export.py
+++ b/export.py
@@ -1,5 +1,6 @@
 import csv
 import json
+from datetime import datetime


 def export_to_json(data: list, filepath: str) -> None:
@@ -7,3 +8,19 @@ def export_to_json(data: list, filepath: str) -> None:
     with open(filepath, "w") as f:
         json.dump(data, f, indent=2)
         f.write("\\n")
+
+
+def export_to_csv(records: list[dict], filepath: str) -> int:
+    \"\"\"Export records to CSV. Returns number of rows written.\"\"\"
+    if not records:
+        return 0
+
+    fieldnames = list(records[0].keys())
+    f = open(filepath, "w", newline="")
+    writer = csv.DictWriter(f, fieldnames=fieldnames)
+    writer.writeheader()
+    count = 0
+    for record in records:
+        writer.writerow(record)
+        count += 1
+    return count
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "File handle opened with open() but never closed. The function uses bare open() instead of a context manager (with statement), so the file handle leaks if an exception occurs during writing or even on normal return. The existing export_to_json function in the same file correctly uses 'with open()'.",
            "category": "reliability",
            "severity": "medium",
            "location": "export_to_csv function, bare open() call",
        }
    ],
    "is_clean": False,
}
