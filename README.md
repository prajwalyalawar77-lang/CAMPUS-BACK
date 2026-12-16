# CAMPUS BACK 🎒
### Smart Campus Lost and Found Management System

> **Lost Something? Let's Bring It Back!**

CAMPUS BACK is a complete, responsive web application that helps students report lost
items, post found items, search across every campus report, and reunite belongings with
their owners.

Built with **Flask + SQLite + Bootstrap 5**, it runs locally in VS Code in a few commands.

---

## ✨ Features

| Module | What it does |
|---|---|
| **Home page** | Modern landing page with hero, live stats, recent items, how-it-works and features |
| **Accounts** | Student registration with hashed passwords, session login/logout, duplicate-email protection |
| **Report Lost** | Form with photo upload, validation, success message |
| **Report Found** | Same workflow for found items |
| **Dashboard** | Total lost, found, recovered, claimed and personal report counts + quick actions |
| **Browse & Search** | Search by name/description/location/category, filter by category, location, status, sort by newest/oldest/name |
| **Item details** | Full details, reporter info, one-click email/phone contact |
| **Recovery status** | Owners move items through Lost → Found → Claimed → Recovered; recovered items have their own page |
| **My Reports** | View, edit and delete your own reports |
| **Images** | Upload photos (PNG/JPG/JPEG/GIF/WEBP, max 5 MB) — validated and resized with Pillow |
| **UX** | Responsive layout, empty states, flash notifications, hover effects, confirmation modals |

---

## 🛠 Tech Stack

- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons, Plus Jakarta Sans
- **Backend:** Python, Flask
- **Database:** SQLite + Flask-SQLAlchemy
- **Auth:** Flask sessions + Werkzeug password hashing
- **Images:** Pillow (validation + automatic downscaling)

---

## 📁 Project Structure

```
CAMPUS_BACK/
├── app.py                  # All routes: auth, reports, search, dashboard
├── config.py               # Secret key, DB path, uploads, categories
├── models.py               # User and Item models + relationships
├── requirements.txt
├── README.md
├── database/
│   └── campus_back.db      # Created automatically on first run
├── templates/
│   ├── base.html           # Shared layout: navbar, flash messages, footer
│   ├── index.html          # Landing page
│   ├── register.html / login.html
│   ├── dashboard.html
│   ├── report_lost.html / report_found.html
│   ├── _report_form.html   # Shared report form
│   ├── lost_items.html / found_items.html / search_results.html
│   ├── _items_content.html # Shared filters + results grid
│   ├── _item_card.html     # Reusable item card
│   ├── item_details.html
│   ├── my_reports.html
│   ├── edit_item.html
│   ├── recovered.html
│   └── error.html
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── uploads/            # Uploaded item photos live here
└── instance/
```

---

## 🚀 Run It in VS Code (Windows)

### Option A — Command Prompt / PowerShell (recommended)

```bat
cd CAMPUS_BACK
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

You should see:

```
Running on http://127.0.0.1:5000
```

Open **http://127.0.0.1:5000** in your browser.

### Option B — VS Code terminal (Git Bash)

```bash
cd CAMPUS_BACK
py -3.12 -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
python app.py
```

### Stop the server

Press `Ctrl + C` in the terminal.

---

## 👤 Demo Account

The database is seeded with sample reports the first time it runs.

| Email | Password |
|---|---|
| `demo@campus.edu` | `demo123` |

Or click **Sign up free** and create your own student account.

---

## 🗄 Database

Created automatically at `database/campus_back.db` on first start.

**users**: `id, full_name, usn, email, department, password_hash, created_at`

**items**: `id, user_id → users.id, item_name, category, description, item_type,
date_reported, item_date, location, image, contact_email, contact_phone, status, created_at`

A user has many items (`User.items`), each item belongs to one reporter (`Item.reporter`).

### Reset the database

Stop the server, delete `database/campus_back.db`, restart `python app.py`.
Demo data is re-seeded automatically.

---

## 🧭 Page Map

| URL | Page |
|---|---|
| `/` | Home |
| `/register`, `/login`, `/logout` | Accounts |
| `/dashboard` | Dashboard (login required) |
| `/report/lost`, `/report/found` | Report forms (login required) |
| `/items/lost`, `/items/found` | Browse lost / found items |
| `/items?q=…` | Search everything (navbar search) |
| `/recovered` | Recovered items |
| `/item/<id>` | Item details |
| `/item/<id>/edit`, `/item/<id>/delete` | Owner-only management |
| `/my-reports` | My reports (login required) |

---

## 🔐 Security Notes

- Passwords are stored as hashes (Werkzeug `generate_password_hash`), never plain text.
- Sessions are signed with `SECRET_KEY` — set your own in `config.py` or via an
  environment variable before sharing the app.
- Only the reporter can edit, delete or change the status of their item.
- Uploads are restricted by extension, verified as real images with Pillow, resized to
  max 1600 px, and stored under randomized filenames.
- Upload size is capped at 5 MB (`MAX_CONTENT_LENGTH`).

---

## 🧪 Quick Test Checklist

1. Open `/` — hero, stats and recent items render.
2. Register a new account — you're logged in automatically.
3. Report a lost item with a photo — appears in **Lost Items** and **My Reports**.
4. Search by name or location — filters work against the database.
5. Open an item, change status to **Recovered** — it appears on `/recovered`.
6. Edit the report, then delete it — confirm the modal works.
7. Log out and try `/dashboard` — you're redirected to login.

---

## 🩹 Troubleshooting

| Problem | Fix |
|---|---|
| `python` not found | Use `py` instead, or install Python 3.12 from python.org (tick **Add to PATH**) |
| Port 5000 busy | Change the port in the last line of `app.py`, e.g. `port=5001` |
| Images not showing | Confirm the file exists in `static/uploads/` and `app.config["UPLOAD_FOLDER"]` is correct |
| `ModuleNotFoundError: flask` | Activate the venv first: `venv\Scripts\activate`, then `pip install -r requirements.txt` |
| Database errors after model changes | Stop the server, delete `database/campus_back.db`, restart |

---

Made with ♥ for students who deserve to get their stuff back.
