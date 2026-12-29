from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class State(db.Model):
    __tablename__ = "state"

    state_id = db.Column(db.Integer, primary_key=True)
    state_name = db.Column(db.String(100), nullable=False)


class LocalGovernment(db.Model):
    __tablename__ = "local_government"

    lg_id = db.Column(db.Integer, primary_key=True)
    lg_name = db.Column(db.String(100), nullable=False)
    state_id = db.Column(db.Integer, db.ForeignKey("state.state_id"), nullable=False)



class Property(db.Model):
    __tablename__ = "properties"

    property_id = db.Column(db.Integer, primary_key=True)
    property_name = db.Column(db.String(100))
    block_number = db.Column(db.String(50))
    house_number = db.Column(db.String(50))



class Resident(db.Model):
    __tablename__ = "resident"

    resident_id = db.Column(db.Integer, primary_key=True)
    resident_fullname = db.Column(db.String(100), nullable=False)
    resident_email = db.Column(db.String(120), unique=True, nullable=False)
    resident_password = db.Column(db.String(255), nullable=False)
    resident_address = db.Column(db.String(200), nullable=False)
    resident_phone = db.Column(db.String(20), nullable=False)
    lg_id = db.Column(db.Integer, db.ForeignKey("local_government.lg_id"), nullable=False)
    state_id = db.Column(db.Integer, db.ForeignKey("state.state_id"), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey("properties.property_id"), nullable=False)
    status = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Administrator(db.Model):
    __tablename__ = "administrator"

    administrator_id = db.Column(db.Integer, primary_key=True)
    administrator_fullname = db.Column(db.String(100), nullable=False)
    administrator_email = db.Column(db.String(120), unique=True, nullable=False)
    administrator_password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class MaintenanceCategory(db.Model):
    __tablename__ = "maintenance_categories"

    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), nullable=False)
    category_description = db.Column(db.Text)


class MaintenanceWorker(db.Model):
    __tablename__ = "maintenance_workers"

    worker_id = db.Column(db.Integer, primary_key=True)
    worker_fullname = db.Column(db.String(100), nullable=False)
    worker_phone = db.Column(db.String(20), nullable=False)
    worker_email = db.Column(db.String(120), unique=True, nullable=False)
    worker_password = db.Column(db.String(255), nullable=False)
    worker_status = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Complaint(db.Model):
    __tablename__ = "complaints"

    complaint_id = db.Column(db.Integer, primary_key=True)
    resident_id = db.Column(db.Integer, db.ForeignKey("resident.resident_id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("maintenance_categories.category_id"), nullable=False)
    category = db.relationship("MaintenanceCategory", backref="complaints")
    worker_id = db.Column(db.Integer, db.ForeignKey("maintenance_workers.worker_id"))
    administrator_id = db.Column(db.Integer, db.ForeignKey("administrator.administrator_id"))
    complaint_title = db.Column(db.String(150), nullable=False)
    complaint_description = db.Column(db.Text, nullable=False)
    complaint_status = db.Column(db.String(30))
    date_submitted = db.Column(db.DateTime, default=datetime.utcnow)
    date_resolved = db.Column(db.DateTime)
    complaint_image = db.Column(db.String(255))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ComplaintUpdate(db.Model):
    __tablename__ = "complaint_updates"

    update_id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey("complaints.complaint_id"), nullable=False)
    user_id = db.Column(db.Integer)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

