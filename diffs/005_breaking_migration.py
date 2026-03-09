DIFF = """\
diff --git a/migrations/versions/005_rename_column.py b/migrations/versions/005_rename_column.py
index 5a6b7c8..9d0e1f2 100644
--- a/migrations/versions/005_rename_column.py
+++ b/migrations/versions/005_rename_column.py
@@ -0,0 +1,18 @@
+\"\"\"Rename user_name to username
+
+Revision ID: a1b2c3d4
+\"\"\"
+from alembic import op
+
+revision = "a1b2c3d4"
+down_revision = "z9y8x7w6"
+
+
+def upgrade():
+    op.alter_column("users", "user_name", new_column_name="username")
+
+
+def downgrade():
+    op.alter_column("users", "username", new_column_name="user_name")
+
diff --git a/models/user.py b/models/user.py
index 6a7b8c9..0d1e2f3 100644
--- a/models/user.py
+++ b/models/user.py
@@ -5,7 +5,7 @@ class User(Base):
     __tablename__ = "users"

     id = Column(Integer, primary_key=True)
-    user_name = Column(String(100), nullable=False)
+    username = Column(String(100), nullable=False)
     email = Column(String(255), unique=True)
     created_at = Column(DateTime, server_default=func.now())
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "Breaking database migration renames a column directly without a safe migration path. In production, this ALTER COLUMN will lock the table and break any running application code that references the old column name. Needs a multi-step migration: add new column, backfill, update code, drop old column.",
            "category": "reliability",
            "severity": "high",
            "location": "upgrade function in migration, ALTER COLUMN rename",
        }
    ],
    "is_clean": False,
}
