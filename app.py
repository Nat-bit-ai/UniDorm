from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash

from records.loader import load_students, load_rooms
from records.checkin import CheckInManager
from algorithms.allocation import allocate


# --------------------------------------------------
# APPLICATION SETUP
# --------------------------------------------------

app = Flask(__name__)
app.secret_key = "unidorm-demo-key"

BASE_DIR = Path(__file__).resolve().parent

STUDENTS_FILE = BASE_DIR / "data" / "sample_students.csv"
ROOMS_FILE = BASE_DIR / "data" / "sample_rooms.csv"

# Load the records once so every page uses the same data.
students_data = load_students(str(STUDENTS_FILE))
rooms_data = load_rooms(str(ROOMS_FILE))

# Run the allocation algorithm.
allocation_result = allocate(students_data, rooms_data)

# Initialize the check-in manager using the allocation result.
manager = CheckInManager(allocation_result, rooms_data)


def dynamic_array_to_list(records):
    """Convert our custom DynamicArray into a Python list for templates."""
    result = []

    for i in range(records.size()):
        result.append(records.get(i))

    return result


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@app.route("/")
def dashboard():
    return render_template("dashboard.html")


# --------------------------------------------------
# STUDENT MANAGEMENT
# --------------------------------------------------

@app.route("/students")
def students():
    student_rows = []

    for i in range(students_data.size()):
        student = students_data.get(i)

        student_rows.append({
            "student_id": student.student_id,
            "name": student.name,
            "location": student.location,
            "priority": student.priority
        })

    return render_template(
        "students.html",
        students=student_rows
    )


# --------------------------------------------------
# ROOM MANAGEMENT
# --------------------------------------------------

@app.route("/rooms")
def rooms():
    room_rows = []

    for i in range(rooms_data.size()):
        room = rooms_data.get(i)

        room_rows.append({
            "room_id": room.room_id,
            "dormitory": room.dormitory,
            "capacity": room.capacity,
            "occupied": room.occupied,
            "available": room.capacity - room.occupied
        })

    return render_template(
        "rooms.html",
        rooms=room_rows
    )


# --------------------------------------------------
# DORMITORY ALLOCATION
# --------------------------------------------------

@app.route("/allocation")
def allocation():
    waiting_students = dynamic_array_to_list(
        allocation_result.waiting_list
    )

    return render_template(
        "allocation.html",
        total_allocated=allocation_result.assignments.size(),
        waiting_students=waiting_students
    )


# --------------------------------------------------
# STUDENT CHECK-IN
# --------------------------------------------------

@app.route("/checkin", methods=["GET", "POST"])
def checkin():

    if request.method == "POST":
        action = request.form.get("action")
        student_id = request.form.get("student_id", "").strip()

        try:
            if action == "request":
                manager.request_checkin(student_id)
                flash("Check-in request submitted successfully.")

            elif action == "process":
                processed_student = manager.process_next()

                if processed_student is None:
                    flash("There are no students waiting in the queue.")
                else:
                    flash(
                        f"Student {processed_student} has been checked in."
                    )

            elif action == "cancel":
                manager.cancel_checkin(student_id)
                flash("Check-in request cancelled.")
            elif action == "checkout":
                manager.checkout_student(student_id)
                flash("Student checked out successfully.")

            elif action == "issue":
                item_name = request.form.get("item_name", "").strip()
                quantity = int(request.form.get("quantity", "1"))

                manager.issue_item(
                    student_id,
                    item_name,
                    quantity
                )

                flash("Item issued successfully.")

            elif action == "return":
                item_name = request.form.get("item_name", "").strip()

                manager.return_item(
                    student_id,
                    item_name
                )

                flash("Item returned successfully.")

            elif action == "update":
                item_name = request.form.get("item_name", "").strip()
                quantity = int(request.form.get("quantity", "1"))

                manager.update_issued_item_quantity(
                    student_id,
                    item_name,
                    quantity
                )

                flash("Issued item quantity updated.")

            else:
                flash("Unknown action.")

        except (ValueError, TypeError) as error:
            flash(str(error))

        return redirect(url_for("checkin"))

    # Retrieve the waiting queue.
    queued_students = dynamic_array_to_list(
        manager.get_queued_students()
    )

    # Retrieve checked-in students and their room assignments.
    checked_in_students = []

    checked_in_ids = manager.get_checked_in_students()

    for i in range(checked_in_ids.size()):
        current_id = checked_in_ids.get(i)

        checked_in_students.append({
            "student_id": current_id,
            "room_id": manager.verify_placement(current_id)
        })

    # Retrieve issued items.
    issued_items = dynamic_array_to_list(
        manager.list_issued_items()
    )

    return render_template(
        "checkin.html",
        queued_students=queued_students,
        checked_in_students=checked_in_students,
        issued_items=issued_items
    )


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)