import os
import uuid
from datetime import datetime

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from PIL import Image as PILImage

from config import Config
from models import Item, User, db

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def login_required(view):
    """Decorator: redirect guests to the login page."""

    from functools import wraps

    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]
    )


def save_image(file_storage):
    """Validate, shrink and save an uploaded image. Returns filename or None."""
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        return None

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file_storage.save(path)

    # Re-encode with Pillow: proves it is a real image and caps the dimensions.
    try:
        if ext == "gif":
            with PILImage.open(path) as probe:
                probe.verify()
        else:
            with PILImage.open(path) as img:
                if ext in {"jpg", "jpeg"} and img.mode not in ("RGB", "L"):
                    img = img.convert("RGB")
                img.thumbnail((1600, 1600))
                img.save(path, optimize=True, quality=88)
    except Exception:
        if os.path.isfile(path):
            os.remove(path)
        return None

    return filename


def delete_image(filename):
    if not filename:
        return
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    if os.path.isfile(path):
        try:
            os.remove(path)
        except OSError:
            pass


def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def get_item_or_404(item_id):
    item = db.session.get(Item, item_id)
    if item is None:
        abort(404)
    return item


def build_query(item_type=None):
    """Apply search / filter / sort parameters from the request."""
    query = Item.query
    if item_type:
        query = query.filter(Item.item_type == item_type)

    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    location = request.args.get("location", "").strip()
    status = request.args.get("status", "").strip()
    sort = request.args.get("sort", "newest")

    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(
                Item.item_name.ilike(like),
                Item.description.ilike(like),
                Item.location.ilike(like),
                Item.category.ilike(like),
            )
        )
    if category:
        query = query.filter(Item.category == category)
    if location:
        query = query.filter(Item.location.ilike(f"%{location}%"))
    if status:
        query = query.filter(Item.status == status)

    if sort == "oldest":
        query = query.order_by(Item.date_reported.asc())
    elif sort == "name":
        query = query.order_by(Item.item_name.asc())
    else:
        query = query.order_by(Item.date_reported.desc())

    return query.limit(200).all()


# ---------------------------------------------------------------------------
# Request lifecycle
# ---------------------------------------------------------------------------
@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")
    g.user = db.session.get(User, user_id) if user_id else None


@app.context_processor
def inject_globals():
    return {
        "categories": app.config["ITEM_CATEGORIES"],
        "all_statuses": app.config["ITEM_STATUSES"],
        "current_year": datetime.now().year,
        "today": datetime.now().strftime("%Y-%m-%d"),
    }


@app.errorhandler(404)
def not_found(_e):
    return render_template("error.html", code=404,
                           message="We couldn't find that page."), 404


@app.errorhandler(413)
def too_large(_e):
    flash("Image is too large. Please upload a file under 5 MB.", "danger")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    stats = {
        "lost": Item.query.filter_by(item_type="Lost").count(),
        "found": Item.query.filter_by(item_type="Found").count(),
        "recovered": Item.query.filter_by(status="Recovered").count(),
        "users": User.query.count(),
    }
    recent = Item.query.order_by(Item.date_reported.desc()).limit(6).all()
    return render_template("index.html", stats=stats, recent=recent)


@app.route("/dashboard")
@login_required
def dashboard():
    stats = {
        "lost": Item.query.filter_by(item_type="Lost").count(),
        "found": Item.query.filter_by(item_type="Found").count(),
        "recovered": Item.query.filter_by(status="Recovered").count(),
        "claimed": Item.query.filter_by(status="Claimed").count(),
        "my_reports": Item.query.filter_by(user_id=g.user.id).count(),
    }
    recent = Item.query.order_by(Item.date_reported.desc()).limit(8).all()
    return render_template("dashboard.html", stats=stats, recent=recent)


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        usn = request.form.get("usn", "").strip()
        email = request.form.get("email", "").strip().lower()
        department = request.form.get("department", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        errors = []
        if not full_name:
            errors.append("Full name is required.")
        if not usn:
            errors.append("Student USN is required.")
        if not email or "@" not in email:
            errors.append("A valid email address is required.")
        if not department:
            errors.append("Department is required.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if User.query.filter_by(email=email).first():
            errors.append("An account with this email already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template(
                "register.html",
                form={"full_name": full_name, "usn": usn,
                      "email": email, "department": department},
            )

        user = User(full_name=full_name, usn=usn, email=email, department=department)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        session["user_id"] = user.id
        flash(f"Welcome to CAMPUS BACK, {user.full_name.split()[0]}! Your account is ready.", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html", form={})


@app.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()
        if user is None or not user.check_password(password):
            flash("Invalid email or password. Please try again.", "danger")
            return render_template("login.html", email=email)

        session.clear()
        session["user_id"] = user.id
        flash(f"Welcome back, {user.full_name.split()[0]}!", "success")

        next_url = request.args.get("next")
        if next_url and next_url.startswith("/"):
            return redirect(next_url)
        return redirect(url_for("dashboard"))

    return render_template("login.html", email="")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out. See you soon!", "info")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Reporting items
# ---------------------------------------------------------------------------
def handle_report(item_type, template):
    date_label = "date_lost" if item_type == "Lost" else "date_found"
    if request.method == "POST":
        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        item_date = parse_date(request.form.get("item_date", ""))
        location = request.form.get("location", "").strip()
        contact_email = request.form.get("contact_email", "").strip()
        contact_phone = request.form.get("contact_phone", "").strip()
        image_file = request.files.get("image")

        errors = []
        if not item_name:
            errors.append("Item name is required.")
        if category not in app.config["ITEM_CATEGORIES"]:
            errors.append("Please choose a valid category.")
        if not description:
            errors.append("Please add a short description.")
        if item_date is None:
            errors.append("Please choose a valid date.")
        elif item_date > datetime.now().date():
            errors.append("The date cannot be in the future.")
        if not location:
            errors.append("Please enter the campus location.")
        if not contact_email or "@" not in contact_email:
            errors.append("A valid contact email is required.")
        if not contact_phone or len(contact_phone) < 7:
            errors.append("A valid contact phone number is required.")
        if image_file and image_file.filename and not allowed_file(image_file.filename):
            errors.append("Images must be PNG, JPG, JPEG, GIF or WEBP.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template(template, item_type=item_type,
                                   default_date=request.form.get("item_date", ""),
                                   form=request.form)

        saved_image = save_image(image_file)
        if image_file and image_file.filename and saved_image is None:
            flash("That image couldn't be processed. Please try a different photo.", "danger")
            return render_template(template, item_type=item_type,
                                   default_date=request.form.get("item_date", ""),
                                   form=request.form)

        item = Item(
            user_id=g.user.id,
            item_name=item_name,
            category=category,
            description=description,
            item_type=item_type,
            item_date=item_date,
            location=location,
            image=saved_image,
            contact_email=contact_email,
            contact_phone=contact_phone,
            status=item_type,
        )
        db.session.add(item)
        db.session.commit()
        flash(f'Your {item_type.lower()} item report for "{item.item_name}" was submitted successfully!', "success")
        return redirect(url_for("item_details", item_id=item.id))

    return render_template(template, item_type=item_type,
                           default_date=datetime.now().strftime("%Y-%m-%d"), form={})


@app.route("/report/lost", methods=["GET", "POST"])
@login_required
def report_lost():
    return handle_report("Lost", "report_lost.html")


@app.route("/report/found", methods=["GET", "POST"])
@login_required
def report_found():
    return handle_report("Found", "report_found.html")


# ---------------------------------------------------------------------------
# Browsing, search and filters
# ---------------------------------------------------------------------------
def render_listing(template, item_type=None, title=""):
    items = build_query(item_type)
    return render_template(
        template,
        items=items,
        page_title=title,
        active_type=item_type,
        q=request.args.get("q", "").strip(),
        selected_category=request.args.get("category", "").strip(),
        selected_location=request.args.get("location", "").strip(),
        selected_status=request.args.get("status", "").strip(),
        selected_sort=request.args.get("sort", "newest"),
    )


@app.route("/items/lost")
def lost_items():
    return render_listing("lost_items.html", "Lost", "Lost Items")


@app.route("/items/found")
def found_items():
    return render_listing("found_items.html", "Found", "Found Items")


@app.route("/items")
def all_items():
    return render_listing("search_results.html", None, "Search All Items")


@app.route("/recovered")
def recovered_items():
    items = (
        Item.query.filter_by(status="Recovered")
        .order_by(Item.date_reported.desc())
        .all()
    )
    return render_template("recovered.html", items=items)


# ---------------------------------------------------------------------------
# Item details, editing, deletion, status updates
# ---------------------------------------------------------------------------
@app.route("/item/<int:item_id>")
def item_details(item_id):
    item = get_item_or_404(item_id)
    return render_template("item_details.html", item=item)


@app.route("/item/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit_item(item_id):
    item = get_item_or_404(item_id)
    if item.user_id != g.user.id:
        flash("You can only edit your own reports.", "danger")
        return redirect(url_for("item_details", item_id=item.id))

    if request.method == "POST":
        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        item_date = parse_date(request.form.get("item_date", ""))
        location = request.form.get("location", "").strip()
        contact_email = request.form.get("contact_email", "").strip()
        contact_phone = request.form.get("contact_phone", "").strip()
        image_file = request.files.get("image")

        errors = []
        if not item_name:
            errors.append("Item name is required.")
        if category not in app.config["ITEM_CATEGORIES"]:
            errors.append("Please choose a valid category.")
        if not description:
            errors.append("Please add a short description.")
        if item_date is None:
            errors.append("Please choose a valid date.")
        if not location:
            errors.append("Please enter the campus location.")
        if not contact_email or "@" not in contact_email:
            errors.append("A valid contact email is required.")
        if not contact_phone or len(contact_phone) < 7:
            errors.append("A valid contact phone number is required.")
        if image_file and image_file.filename and not allowed_file(image_file.filename):
            errors.append("Images must be PNG, JPG, JPEG, GIF or WEBP.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("edit_item.html", item=item)

        item.item_name = item_name
        item.category = category
        item.description = description
        item.item_date = item_date
        item.location = location
        item.contact_email = contact_email
        item.contact_phone = contact_phone
        if image_file and image_file.filename:
            new_image = save_image(image_file)
            if new_image is None:
                flash("That image couldn't be processed. Please try a different photo.", "danger")
                return render_template("edit_item.html", item=item)
            delete_image(item.image)
            item.image = new_image

        db.session.commit()
        flash("Your report was updated successfully.", "success")
        return redirect(url_for("item_details", item_id=item.id))

    return render_template("edit_item.html", item=item)


@app.route("/item/<int:item_id>/status", methods=["POST"])
@login_required
def update_status(item_id):
    item = get_item_or_404(item_id)
    if item.user_id != g.user.id:
        flash("You can only update your own reports.", "danger")
        return redirect(url_for("item_details", item_id=item.id))

    new_status = request.form.get("status", "").strip()
    if new_status not in app.config["ITEM_STATUSES"]:
        flash("Invalid status.", "danger")
        return redirect(url_for("item_details", item_id=item.id))

    item.status = new_status
    db.session.commit()
    flash(f'Status of "{item.item_name}" updated to {new_status}.', "success")
    return redirect(url_for("item_details", item_id=item.id))


@app.route("/item/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):
    item = get_item_or_404(item_id)
    if item.user_id != g.user.id:
        flash("You can only delete your own reports.", "danger")
        return redirect(url_for("item_details", item_id=item.id))

    name = item.item_name
    delete_image(item.image)
    db.session.delete(item)
    db.session.commit()
    flash(f'Report for "{name}" was deleted.', "info")
    return redirect(url_for("my_reports"))


@app.route("/my-reports")
@login_required
def my_reports():
    items = (
        Item.query.filter_by(user_id=g.user.id)
        .order_by(Item.date_reported.desc())
        .all()
    )
    stats = {
        "total": len(items),
        "lost": sum(1 for i in items if i.item_type == "Lost"),
        "found": sum(1 for i in items if i.item_type == "Found"),
        "recovered": sum(1 for i in items if i.status == "Recovered"),
    }
    return render_template("my_reports.html", items=items, stats=stats)


# ---------------------------------------------------------------------------
# Database bootstrap & demo data
# ---------------------------------------------------------------------------
def seed_demo_data():
    """Create a demo account and a few sample reports on first run."""
    if User.query.first() is not None:
        return

    demo = User(full_name="Demo Student", usn="1CB21CS001",
                email="demo@campus.edu", department="Computer Science")
    demo.set_password("demo123")
    db.session.add(demo)
    db.session.flush()

    samples = [
        ("Black Dell Laptop", "Laptop",
         "Black Dell Inspiron laptop in a grey sleeve. Has a Qoder sticker on the lid.",
         "Lost", "2026-12-01", "Central Library, 2nd Floor", "Lost"),
        ("Blue Water Bottle", "Other",
         "Blue steel water bottle with a university logo and a small dent near the base.",
         "Found", "2026-12-02", "Canteen Block B", "Found"),
        ("Student ID Card", "ID Card",
         "ID card for 1CB21CS045, found near the main gate security desk.",
         "Found", "2026-11-29", "Main Gate", "Claimed"),
        ("Bunch of Keys", "Keys",
         "Three keys on a red keychain, one looks like a hostel room key.",
         "Lost", "2026-11-28", "Sports Complex", "Recovered"),
        ("Noise-Cancelling Headphones", "Electronics",
         "White over-ear headphones, slightly scratched on the left cup.",
         "Lost", "2026-12-03", "Computer Lab 3", "Lost"),
        ("Brown Leather Wallet", "Wallet",
         "Brown wallet with some cash and a library card inside. Please return if found.",
         "Found", "2026-12-03", "Bus Parking Area", "Found"),
    ]

    for name, cat, desc, itype, date_str, loc, status in samples:
        db.session.add(
            Item(
                user_id=demo.id,
                item_name=name,
                category=cat,
                description=desc,
                item_type=itype,
                item_date=datetime.strptime(date_str, "%Y-%m-%d").date(),
                location=loc,
                contact_email="demo@campus.edu",
                contact_phone="9876543210",
                status=status,
            )
        )
    db.session.commit()


with app.app_context():
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    db.create_all()
    seed_demo_data()


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
