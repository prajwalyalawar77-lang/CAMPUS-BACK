from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    usn = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    department = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship(
        "Item", backref="reporter", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def initials(self):
        parts = [p for p in self.full_name.split() if p]
        if not parts:
            return "?"
        if len(parts) == 1:
            return parts[0][0].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    def __repr__(self):
        return f"<User {self.email}>"


class Item(db.Model):
    __tablename__ = "items"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    item_name = db.Column(db.String(150), nullable=False, index=True)
    category = db.Column(db.String(60), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    item_type = db.Column(db.String(10), nullable=False, index=True)  # Lost / Found
    date_reported = db.Column(db.DateTime, default=datetime.utcnow)
    item_date = db.Column(db.Date, nullable=False)  # date lost or date found
    location = db.Column(db.String(150), nullable=False, index=True)
    image = db.Column(db.String(255))  # stored filename inside static/uploads
    contact_email = db.Column(db.String(150), nullable=False)
    contact_phone = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Lost")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def status_class(self):
        return {
            "Lost": "status-lost",
            "Found": "status-found",
            "Claimed": "status-claimed",
            "Recovered": "status-recovered",
        }.get(self.status, "status-lost")

    @property
    def type_class(self):
        return "type-lost" if self.item_type == "Lost" else "type-found"

    @property
    def category_icon(self):
        icons = {
            "Electronics": "bi-cpu",
            "Mobile Phone": "bi-phone",
            "Laptop": "bi-laptop",
            "ID Card": "bi-person-vcard",
            "Keys": "bi-key",
            "Wallet": "bi-wallet2",
            "Bag / Backpack": "bi-backpack",
            "Books & Notes": "bi-book",
            "Clothing": "bi-bag-heart",
            "Accessories": "bi-watch",
            "Sports Equipment": "bi-dribbble",
            "Other": "bi-box-seam",
        }
        return icons.get(self.category, "bi-box-seam")

    def __repr__(self):
        return f"<Item {self.item_name} ({self.item_type})>"
