DIFF = """\
diff --git a/cache.py b/cache.py
index 8a9b0c1..2d3e4f5 100644
--- a/cache.py
+++ b/cache.py
@@ -1,5 +1,6 @@
 from sqlalchemy.orm import Session
 from models import Product, Category
+from typing import List


 def get_products_by_category(db: Session, category_id: int):
@@ -7,3 +8,18 @@ def get_products_by_category(db: Session, category_id: int):
         .filter(Product.category_id == category_id)
         .all()
     )
+
+
+def build_catalog_response(db: Session) -> List[dict]:
+    \"\"\"Build the full product catalog for the API response.\"\"\"
+    categories = db.query(Category).all()
+    catalog = []
+    for category in categories:
+        products = db.query(Product).filter(
+            Product.category_id == category.id
+        ).all()
+        catalog.append({
+            "category": category.name,
+            "products": [{"id": p.id, "name": p.name, "price": p.price} for p in products],
+        })
+    return catalog
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "N+1 query pattern. The code queries all categories, then executes a separate query for products in each category inside a loop. For N categories, this runs N+1 database queries instead of using a JOIN or eager loading (joinedload/subqueryload). Will degrade significantly as categories grow.",
            "category": "performance",
            "severity": "medium",
            "location": "build_catalog_response function, query inside for loop",
        }
    ],
    "is_clean": False,
}
