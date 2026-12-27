
import os
import sqlite3
from difflib import SequenceMatcher

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

DATABASE = os.path.join(app.root_path, "foundora.db")


# =====================================
# DATABASE CONNECTION
# =====================================

def get_db_connection():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


# =====================================
# DATABASE INITIALIZATION
# =====================================

def init_db():

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT NOT NULL,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            location TEXT NOT NULL,
            item_date TEXT NOT NULL,
            status TEXT DEFAULT 'Open'
        )
    """)

    conn.commit()
    conn.close()


# =====================================
# HOMEPAGE
# =====================================

@app.route("/")
def home():

    return render_template("index.html")


# =====================================
# DYNAMIC DASHBOARD
# SEARCH AND FILTERS
# =====================================

@app.route("/dashboard")
def dashboard():

    conn = get_db_connection()

    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    item_type = request.args.get("type", "").strip().lower()

    query = "SELECT * FROM items WHERE 1=1"
    params = []

    # Search by name, description or location
    if search:

        query += """
        AND (
            item_name LIKE ?
            OR description LIKE ?
            OR location LIKE ?
        )
        """

        search_value = "%" + search + "%"

        params.extend([
            search_value,
            search_value,
            search_value
        ])

    # Filter by category
    if category:

        query += " AND category = ?"
        params.append(category)

    # Filter Lost and Found
    if item_type in ["lost", "found"]:

        query += " AND item_type = ?"
        params.append(item_type)

    # Display newest reports first
    query += " ORDER BY id DESC"

    items = conn.execute(
        query, params
    ).fetchall()

    # Get available categories
    categories = conn.execute("""
        SELECT DISTINCT category
        FROM items
        ORDER BY category
    """).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        items=items,
        q=search,
        selected_category=category,
        selected_type=item_type,
        categories=categories
    )


# =====================================
# MARK ITEM AS RETURNED
# =====================================

@app.route("/items/<int:item_id>/returned", methods=["POST"])
def mark_returned(item_id):

    conn = get_db_connection()

    cursor = conn.execute("""
        UPDATE items
        SET status = 'Returned'
        WHERE id = ?
        AND status = 'Open'
    """, (item_id,))

    conn.commit()

    updated = cursor.rowcount

    conn.close()

    if updated == 0:

        return "Report not found or already returned.", 404

    return redirect(url_for("dashboard"))


# =====================================
# SMART LOST AND FOUND MATCHING
# =====================================

@app.route("/matches/<int:item_id>")
def find_matches(item_id):

    conn = get_db_connection()

    # Retrieve selected report
    target = conn.execute(
        "SELECT * FROM items WHERE id = ?",
        (item_id,)
    ).fetchone()

    if target is None:

        conn.close()
        return "Report not found", 404

    # Only Open reports can be matched
    if target["status"] != "Open":

        conn.close()

        return "This report is no longer open for matching.", 400

    # Determine opposite report type
    if target["item_type"] == "lost":

        opposite_type = "found"

    else:

        opposite_type = "lost"

    # Find reports in the same category
    candidates = conn.execute("""
        SELECT * FROM items
        WHERE item_type = ?
        AND LOWER(TRIM(category)) = LOWER(TRIM(?))
        AND status = 'Open'
        AND id != ?
        ORDER BY id DESC
    """, (
        opposite_type,
        target["category"],
        item_id
    )).fetchall()

    conn.close()

    # Compare item names
    matches = []

    target_name = target["item_name"].strip().casefold()

    for candidate in candidates:

        candidate_name = candidate["item_name"].strip().casefold()

        similarity = SequenceMatcher(
            None,
            target_name,
            candidate_name
        ).ratio()

        if similarity >= 0.45:

            matches.append({
                "item": candidate,
                "similarity": round(similarity * 100)
            })

    # Highest similarity first
    matches.sort(
        key=lambda match: match["similarity"],
        reverse=True
    )

    return render_template(
        "matches.html",
        target=target,
        matches=matches
    )


# =====================================
# LOST AND FOUND REPORTING
# =====================================

@app.route("/report/<item_type>", methods=["GET", "POST"])
def report(item_type):

    if item_type not in ["lost", "found"]:

        return "Invalid report type", 404

    if request.method == "POST":

        report_data = {

            "item_name": request.form.get(
                "item_name", ""
            ).strip(),

            "category": request.form.get(
                "category", ""
            ).strip(),

            "description": request.form.get(
                "description", ""
            ).strip(),

            "location": request.form.get(
                "location", ""
            ).strip(),

            "date": request.form.get(
                "date", ""
            ).strip()
        }

        # Validate submitted information
        if not all(report_data.values()):

            return "Please complete all fields", 400

        conn = get_db_connection()

        # Insert report into database
        cursor = conn.execute("""
            INSERT INTO items (
                item_type,
                item_name,
                category,
                description,
                location,
                item_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            item_type,
            report_data["item_name"],
            report_data["category"],
            report_data["description"],
            report_data["location"],
            report_data["date"]
        ))

        report_id = cursor.lastrowid

        conn.commit()
        conn.close()

        # Redirect after successful submission
        return redirect(
            url_for(
                "report_success",
                report_id=report_id
            )
        )

    return render_template(
        "report.html",
        item_type=item_type,
        submitted=False
    )


# =====================================
# REPORT SUBMISSION CONFIRMATION
# =====================================

@app.route("/report/success/<int:report_id>")
def report_success(report_id):

    conn = get_db_connection()

    record = conn.execute(
        "SELECT * FROM items WHERE id = ?",
        (report_id,)
    ).fetchone()

    conn.close()

    if record is None:

        return "Report not found", 404

    return render_template(
        "report.html",
        item_type=record["item_type"],
        submitted=True,
        report=dict(record)
    )


# =====================================
# START APPLICATION
# =====================================

if __name__ == "__main__":

    init_db()

    app.run(
        debug=True,
        use_reloader=False
    )
