DIFF = """\
diff --git a/user_service.py b/user_service.py
index 1a2b3c4..5d6e7f8 100644
--- a/user_service.py
+++ b/user_service.py
@@ -10,6 +10,15 @@ class UserService:
     def __init__(self, api_url: str):
         self.api_url = api_url

+    def get_user_from_api(self, user_id: str) -> dict:
+        \"\"\"Fetch user data from the external API.\"\"\"
+        response = requests.get(f"{self.api_url}/users/{user_id}")
+        return response.json()
+
+    def get_user_email(self, user_id: str) -> str:
+        data = self.get_user_from_api(user_id)
+        return data["email"]
+
     def get_cached_user(self, user_id: str) -> dict:
         if user_id in self._cache:
             return self._cache[user_id]
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "HTTP request has no error handling. No try/except around requests.get(), no status code check with raise_for_status(). Will crash on network errors or non-200 responses.",
            "category": "reliability",
            "severity": "high",
            "location": "get_user_from_api method",
        }
    ],
    "is_clean": False,
}
