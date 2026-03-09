DIFF = """\
diff --git a/config.py b/config.py
index 7a8b9c0..1d2e3f4 100644
--- a/config.py
+++ b/config.py
@@ -1,10 +1,15 @@
 import os


-class Config:
-    DEBUG = False
-    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///dev.db")
+class BaseConfig:
+    DEBUG = os.environ.get("DEBUG", "false").lower() == "true"


-class DevConfig(Config):
+class DevConfig(BaseConfig):
     DEBUG = True
+    DATABASE_URL = "sqlite:///dev.db"
+
+
+class ProdConfig(BaseConfig):
+    DEBUG = False
+    DATABASE_URL = "postgresql://admin:s3cret_pass@prod-db.internal.company.com:5432/myapp"
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "Production database URL with credentials is hardcoded directly in the source code. The ProdConfig class contains a full connection string including username, password, host, and database name instead of reading from environment variables. This leaks infrastructure details and credentials into version control.",
            "category": "security",
            "severity": "high",
            "location": "ProdConfig class, DATABASE_URL",
        }
    ],
    "is_clean": False,
}
