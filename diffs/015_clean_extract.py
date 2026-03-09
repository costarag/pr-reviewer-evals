DIFF = """\
diff --git a/formatter.py b/formatter.py
index 6a7b8c9..0d1e2f3 100644
--- a/formatter.py
+++ b/formatter.py
@@ -1,12 +1,18 @@
 from typing import List


+def _format_single_name(name: str) -> str:
+    \"\"\"Normalize a single name: strip whitespace, title case.\"\"\"
+    return name.strip().title()
+
+
 def format_names(names: List[str]) -> List[str]:
-    result = []
-    for name in names:
-        cleaned = name.strip().title()
-        result.append(cleaned)
-    return result
+    \"\"\"Format a list of names by normalizing each one.\"\"\"
+    return [_format_single_name(n) for n in names]
+
+
+def format_full_name(first: str, last: str) -> str:
+    \"\"\"Format a full name from parts.\"\"\"
+    return f"{_format_single_name(first)} {_format_single_name(last)}"

diff --git a/tests/test_formatter.py b/tests/test_formatter.py
index 7a8b9c0..1d2e3f4 100644
--- a/tests/test_formatter.py
+++ b/tests/test_formatter.py
@@ -1,6 +1,20 @@
-from formatter import format_names
+from formatter import format_names, format_full_name, _format_single_name


 def test_format_names():
     assert format_names(["  alice ", "BOB"]) == ["Alice", "Bob"]
+
+
+def test_format_names_empty():
+    assert format_names([]) == []
+
+
+def test_format_single_name():
+    assert _format_single_name("  alice  ") == "Alice"
+    assert _format_single_name("BOB") == "Bob"
+
+
+def test_format_full_name():
+    assert format_full_name("alice", "smith") == "Alice Smith"
+    assert format_full_name("  BOB  ", "  jones  ") == "Bob Jones"
"""

GROUND_TRUTH = {
    "issues": [],
    "is_clean": True,
}
