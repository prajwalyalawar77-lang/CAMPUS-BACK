import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Application configuration."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "campus-back-secret-key-change-me")

    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(
        BASE_DIR, "database", "campus_back.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max upload

    ITEM_CATEGORIES = [
        "Electronics",
        "Mobile Phone",
        "Laptop",
        "ID Card",
        "Keys",
        "Wallet",
        "Bag / Backpack",
        "Books & Notes",
        "Clothing",
        "Accessories",
        "Sports Equipment",
        "Other",
    ]

    ITEM_STATUSES = ["Lost", "Found", "Claimed", "Recovered"]
