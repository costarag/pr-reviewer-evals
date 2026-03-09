DIFF = """\
diff --git a/auth.py b/auth.py
index 3a4b5c6..7d8e9f0 100644
--- a/auth.py
+++ b/auth.py
@@ -1,6 +1,7 @@
 import sqlite3
 import hashlib
+from typing import Optional

 DB_PATH = "app.db"

@@ -10,3 +11,14 @@ def get_db():

 def hash_password(password: str) -> str:
     return hashlib.sha256(password.encode()).hexdigest()
+
+
+def authenticate_user(username: str, password: str) -> Optional[dict]:
+    \"\"\"Authenticate user against the database.\"\"\"
+    db = get_db()
+    hashed = hash_password(password)
+    query = f"SELECT id, username, role FROM users WHERE username = '{username}' AND password_hash = '{hashed}'"
+    cursor = db.execute(query)
+    row = cursor.fetchone()
+    if row:
+        return {"id": row[0], "username": row[1], "role": row[2]}
+    return None
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "SQL injection vulnerability. User-supplied username is interpolated directly into the SQL query using an f-string instead of using parameterized queries. An attacker can bypass authentication or extract data by injecting SQL through the username field.",
            "category": "security",
            "severity": "critical",
            "location": "authenticate_user function, query construction",
        }
    ],
    "is_clean": False,
}
