import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from .models import db, Resident, State, LocalGovernment, Property, Complaint, MaintenanceCategory, Administrator, ComplaintUpdate, MaintenanceWorker

main = Blueprint("main", __name__)


@main.route("/")
def home():
    return render_template("index.html")


@main.route("/api/local-governments/<int:state_id>")
def get_local_governments(state_id):
    local_governments = LocalGovernment.query.filter_by(
        state_id=state_id
    ).order_by(LocalGovernment.lg_name).all()

    return jsonify([
        {"id": lg.lg_id, "name": lg.lg_name}
        for lg in local_governments
    ])


@main.route("/api/properties")
def get_properties():
    properties = Property.query.order_by(Property.property_id).all()

    return jsonify([
        {
            "id": prop.property_id,
            "name": (
                f"{prop.property_name} - Block {prop.block_number}, House {prop.house_number}"
                if prop.property_name and prop.block_number and prop.house_number
                else prop.property_name or (
                    f"Block {prop.block_number or ''} "
                    f"House {prop.house_number or ''}"
                ).strip()
        )
        }
        for prop in properties
    ])


@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    fullname = request.form.get("fullname", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not all([fullname, email, phone, address, password, confirm_password]):
        return "Please fill in all required fields."

    if password != confirm_password:
        return "Passwords do not match."

    try:
        state_choice = request.form.get("state_id", "")
        lg_choice = request.form.get("lg_id", "")
        property_choice = request.form.get("property_id", "")

        # State
        if state_choice == "other":
            state_name = request.form.get("other_state", "").strip()
            if not state_name:
                return "Please enter your state."

            state = State.query.filter(
                db.func.lower(State.state_name) == state_name.lower()
            ).first()

            if state is None:
                state = State(state_name=state_name)
                db.session.add(state)
                db.session.flush()
        else:
            state = db.session.get(State, int(state_choice))
            if state is None:
                return "Please select a valid state."

        # Local Government
        if lg_choice == "other":
            lg_name = request.form.get("other_lg", "").strip()
            if not lg_name:
                return "Please enter your Local Government."

            local_government = LocalGovernment.query.filter(
                db.func.lower(LocalGovernment.lg_name) == lg_name.lower(),
                LocalGovernment.state_id == state.state_id
            ).first()

            if local_government is None:
                local_government = LocalGovernment(
                    lg_name=lg_name,
                    state_id=state.state_id
                )
                db.session.add(local_government)
                db.session.flush()
        else:
            local_government = db.session.get(
                LocalGovernment, int(lg_choice)
            )

            if (
                local_government is None
                or local_government.state_id != state.state_id
            ):
                return "Please select a Local Government belonging to your state."

        # Property
        if property_choice == "other":
            property_name = request.form.get("other_property", "").strip()
            if not property_name:
                return "Please enter your property name."

            property_record = Property.query.filter(
                db.func.lower(Property.property_name) == property_name.lower()
            ).first()

            if property_record is None:
                property_record = Property(property_name=property_name)
                db.session.add(property_record)
                db.session.flush()
        else:
            property_record = db.session.get(
                Property, int(property_choice)
            )
            if property_record is None:
                return "Please select a valid property."

        resident = Resident(
            resident_fullname=fullname,
            resident_email=email,
            resident_phone=phone,
            resident_address=address,
            resident_password=generate_password_hash(password),
            state_id=state.state_id,
            lg_id=local_government.lg_id,
            property_id=property_record.property_id,
            status="Active"
        )

        db.session.add(resident)
        db.session.commit()

        flash("Registration successful! Please log in to your account.", "success")
        return redirect(url_for("main.login"))

    except ValueError:
        db.session.rollback()
        return "Please select valid State, Local Government, and Property options."

    except IntegrityError:
        db.session.rollback()
        return "Registration failed. This email may already be registered."

    except Exception:
        db.session.rollback()
        return "Something went wrong. Please try again."


@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        flash("Please enter your email and password.")
        return redirect(url_for("main.login"))

    resident = Resident.query.filter_by(
        resident_email=email
    ).first()

    if resident and check_password_hash(
        resident.resident_password, password
    ):
        session["resident_id"] = resident.resident_id
        session["resident_name"] = resident.resident_fullname

        return redirect(url_for("main.dashboard"))

    flash("Invalid email or password.")
    return redirect(url_for("main.login"))

@main.route("/dashboard")
def dashboard():
    if "resident_id" not in session:
        return redirect(url_for("main.login"))

    complaints = Complaint.query.filter_by(
        resident_id=session["resident_id"]
    ).order_by(Complaint.date_submitted.desc()).all()

    complaint_updates = {}

    for complaint in complaints:
        updates = ComplaintUpdate.query.filter_by(
            complaint_id=complaint.complaint_id
        ).order_by(ComplaintUpdate.created_at.desc()).all()

        complaint_updates[complaint.complaint_id] = updates

    return render_template(
        "dashboard.html",
        complaints=complaints,
        complaint_updates=complaint_updates
    )




@main.route("/complaint/new", methods=["GET", "POST"])
def new_complaint():
    if "resident_id" not in session:
        return redirect(url_for("main.login"))

    categories = MaintenanceCategory.query.all()

    if request.method == "POST":
        title = request.form.get("complaint_title", "").strip()
        category_id = request.form.get("category_id")
        description = request.form.get("complaint_description", "").strip()
        image = request.files.get("complaint_image")

        # Check required fields
        if not title or not category_id or not description:
            flash("Please complete all required fields.")
            return redirect(url_for("main.new_complaint"))

        # Validate the category ID
        try:
            category_id = int(category_id)
        except (TypeError, ValueError):
            flash("Please select a valid maintenance category.")
            return redirect(url_for("main.new_complaint"))

        category = db.session.get(MaintenanceCategory, category_id)

        if category is None:
            flash("Please select a valid maintenance category.")
            return redirect(url_for("main.new_complaint"))

        image_filename = None

        # Handle an optional image upload
        if image and image.filename:
            allowed_extensions = {"png", "jpg", "jpeg", "webp"}
            extension = image.filename.rsplit(".", 1)[-1].lower()

            if "." not in image.filename or extension not in allowed_extensions:
                flash("Please upload a PNG, JPG, JPEG, or WEBP picture.")
                return redirect(url_for("main.new_complaint"))

            upload_folder = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "static",
                "uploads"
            )
            os.makedirs(upload_folder, exist_ok=True)

            image_filename = secure_filename(image.filename)

            if not image_filename:
                flash("Please choose a valid image filename.")
                return redirect(url_for("main.new_complaint"))

            image_path = os.path.join(upload_folder, image_filename)

            # Avoid overwriting an image with the same filename
            base, ext = os.path.splitext(image_filename)
            counter = 1

            while os.path.exists(image_path):
                image_filename = f"{base}_{counter}{ext}"
                image_path = os.path.join(upload_folder, image_filename)
                counter += 1

            image.save(image_path)

        # Create the complaint
        complaint = Complaint(
            resident_id=session["resident_id"],
            category_id=category_id,
            complaint_title=title,
            complaint_description=description,
            complaint_status="Open",
            complaint_image=image_filename
        )

        db.session.add(complaint)
        db.session.commit()

        flash("Your complaint has been submitted successfully!")
        return redirect(url_for("main.dashboard"))

    return render_template("complaint.html", categories=categories)

@main.route("/logout")
def logout():
    session.clear()
    flash("You have logged out successfully.")
    return redirect(url_for("main.login"))


@main.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form.get("administrator_email", "").strip()
        password = request.form.get("administrator_password", "")

        administrator = Administrator.query.filter_by(
            administrator_email=email
        ).first()

        if administrator and check_password_hash(
            administrator.administrator_password, password
        ):
            session["administrator_id"] = administrator.administrator_id
            session["administrator_name"] = administrator.administrator_fullname

            return redirect(url_for("main.admin_dashboard"))

        flash("Invalid administrator email or password.")
        return redirect(url_for("main.admin_login"))

    return render_template("admin_login.html")



@main.route("/admin/dashboard")
def admin_dashboard():
    if "administrator_id" not in session:
        return redirect(url_for("main.admin_login"))

    complaints = Complaint.query.order_by(
        Complaint.date_submitted.desc()
    ).all()
    workers = MaintenanceWorker.query.order_by(MaintenanceWorker.worker_fullname).all()

    residents = Resident.query.all()

    return render_template(
        "admin_dashboard.html",
        complaints=complaints,
        residents=residents,
        workers=workers
    )
@main.route("/admin/logout")
def admin_logout():
    session.clear()

    flash("You have logged out successfully.")
    return redirect(url_for("main.admin_login"))


@main.route("/admin/complaint/<int:complaint_id>/status", methods=["POST"])
def update_complaint_status(complaint_id):
    if "administrator_id" not in session:
        return redirect(url_for("main.admin_login"))

    complaint = Complaint.query.get_or_404(complaint_id)
    new_status = request.form.get("complaint_status", "")

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if new_status in allowed_statuses:
        old_status = complaint.complaint_status or "Open"

        if old_status != new_status:
            complaint.complaint_status = new_status

            update = ComplaintUpdate(
                complaint_id=complaint.complaint_id,
                user_id=None,
                message=f"Complaint status changed from {old_status} to {new_status} by administrator."
            )

            db.session.add(update)

        db.session.commit()
        flash("Complaint status updated successfully.")
    else:
        flash("Invalid complaint status.")

    return redirect(url_for("main.admin_dashboard"))


@main.route("/admin/complaint/<int:complaint_id>/assign-worker", methods=["POST"])
def assign_complaint_worker(complaint_id):
    if "administrator_id" not in session:
        return redirect(url_for("main.admin_login"))

    complaint = Complaint.query.get_or_404(complaint_id)
    worker_id = request.form.get("worker_id", "")

    if not worker_id.isdigit():
        flash("Please select a valid maintenance worker.")
        return redirect(url_for("main.admin_dashboard"))

    worker = MaintenanceWorker.query.get(int(worker_id))

    if worker is None:
        flash("Maintenance worker not found.")
        return redirect(url_for("main.admin_dashboard"))

    old_worker_id = complaint.worker_id
    complaint.worker_id = worker.worker_id

    if old_worker_id != worker.worker_id:
        update = ComplaintUpdate(
            complaint_id=complaint.complaint_id,
            user_id=None,
            message=f"Maintenance worker {worker.worker_fullname} assigned to this complaint by administrator."
        )
        db.session.add(update)

    db.session.commit()
    flash(f"{worker.worker_fullname} assigned successfully.")

    return redirect(url_for("main.admin_dashboard"))


@main.route("/worker/login", methods=["GET", "POST"])
def worker_login():
    if request.method == "POST":
        email = request.form.get("worker_email", "").strip().lower()
        password = request.form.get("worker_password", "")

        worker = MaintenanceWorker.query.filter_by(
            worker_email=email
        ).first()

        if worker and check_password_hash(
            worker.worker_password, password
        ):
            session["worker_id"] = worker.worker_id
            session["worker_name"] = worker.worker_fullname

            return redirect(url_for("main.worker_dashboard"))

        flash("Invalid worker email or password.")
        return redirect(url_for("main.worker_login"))

    return render_template("worker_login.html")

@main.route("/worker/dashboard")
def worker_dashboard():
    if "worker_id" not in session:
        return redirect(url_for("main.worker_login"))

    complaints = Complaint.query.filter_by(
        worker_id=session["worker_id"]
    ).order_by(Complaint.complaint_id.desc()).all()

    return render_template(
        "worker_dashboard.html",
        complaints=complaints
    )
    
@main.route("/worker/logout")
def worker_logout():
    session.clear()

    flash("You have logged out successfully.")
    return redirect(url_for("main.worker_login"))


@main.route("/worker/complaint/<int:complaint_id>/status", methods=["POST"])
def worker_update_complaint_status(complaint_id):
    if "worker_id" not in session:
        return redirect(url_for("main.worker_login"))

    complaint = Complaint.query.filter_by(
        complaint_id=complaint_id,
        worker_id=session["worker_id"]
    ).first_or_404()

    new_status = request.form.get("status", "").strip()

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if new_status not in allowed_statuses:
        flash("Invalid complaint status.")
        return redirect(url_for("main.worker_dashboard"))

    complaint.complaint_status = new_status

    update = ComplaintUpdate(
        complaint_id=complaint.complaint_id,
        user_id=None,
        message=f"Maintenance worker {session.get('worker_name', '')} changed the status to {new_status}."
    )

    db.session.add(update)
    db.session.commit()

    flash("Job status updated successfully.")
    return redirect(url_for("main.worker_dashboard"))
