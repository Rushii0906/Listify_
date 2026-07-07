# 📝 Flask Todo App with Progress Tracker

A clean, responsive Todo List web application built with Flask. This app lets you add, edit, delete, and toggle tasks with date tracking, a visual progress chart, and a calendar overview — all wrapped in a modern dark theme UI.

---

## 🚀 Features

- ✅ Add, edit, and delete todos
- 🕒 Each task includes a timestamp
- 📊 Live progress tracking (completed vs total tasks)
- 📅 Current date display and calendar integration
- 🌗 Dark mode UI with glassmorphism
- 📱 Responsive layout for desktop and mobile

---

## 🛠 Tech Stack

- **Backend:** Flask (Python), SQLite, SQLAlchemy
- **Frontend:** HTML5, CSS3, JavaScript
- **Libraries:** Chart.js (for progress pie chart), datetime, Flask-SQLAlchemy

---

## 📷 Screenshots

> *(Add screenshots or GIFs of your app here if available)*

---

## 🔧 Getting Started

Follow the steps below to run this project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/todo-progress-tracker.git
cd todo-progress-tracker

### 2. Database Migrations

This project uses **Flask-Migrate** to track database schema alterations. If you pull down updates or run the project for the first time, execute the upgrade command:

```bash
# Apply migrations to the local todo.db database
flask db upgrade
```

To create a new migration after editing the model in `app.py`:

```bash
# Generate the migration script
flask db migrate -m "Description of model edits"

# Apply migrations
flask db upgrade
```

