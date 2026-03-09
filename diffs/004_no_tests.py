DIFF = """\
diff --git a/api_handler.py b/api_handler.py
index 4a5b6c7..8d9e0f1 100644
--- a/api_handler.py
+++ b/api_handler.py
@@ -1,5 +1,6 @@
 from flask import Flask, request, jsonify
 from dataclasses import dataclass
+from datetime import datetime

 app = Flask(__name__)

@@ -8,3 +9,32 @@ app = Flask(__name__)
 @app.route("/health")
 def health():
     return jsonify({"status": "ok"})
+
+
+@dataclass
+class Reservation:
+    user_id: str
+    resource_id: str
+    start_time: datetime
+    end_time: datetime
+
+
+@app.route("/api/v1/reservations", methods=["POST"])
+def create_reservation():
+    data = request.get_json()
+    reservation = Reservation(
+        user_id=data["user_id"],
+        resource_id=data["resource_id"],
+        start_time=datetime.fromisoformat(data["start_time"]),
+        end_time=datetime.fromisoformat(data["end_time"]),
+    )
+    if reservation.end_time <= reservation.start_time:
+        return jsonify({"error": "end_time must be after start_time"}), 400
+    # TODO: check for overlapping reservations
+    db.session.add(reservation)
+    db.session.commit()
+    return jsonify({
+        "id": reservation.id,
+        "user_id": reservation.user_id,
+        "status": "confirmed",
+    }), 201
"""

GROUND_TRUTH = {
    "issues": [
        {
            "description": "New API endpoint added with business logic (reservation creation, time validation) but no tests whatsoever. No unit tests, no integration tests. The endpoint handles user input parsing, validation, and database writes — all untested.",
            "category": "testing",
            "severity": "medium",
            "location": "create_reservation endpoint",
        }
    ],
    "is_clean": False,
}
