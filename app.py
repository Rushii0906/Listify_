import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
import calendar

app = Flask(__name__)

# Use writable /tmp directory for SQLite on Vercel, otherwise local SQLite/environment fallback
if os.environ.get('VERCEL') == '1' or 'VERCEL' in os.environ:
    database_url = 'sqlite:////tmp/todo.db'
else:
    database_url = os.environ.get('DATABASE_URL', 'sqlite:///todo.db')
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
db = SQLAlchemy(app)
migrate = Migrate(app, db)

with app.app_context():
    if os.environ.get('VERCEL') == '1' or 'VERCEL' in os.environ:
        db.create_all()

class Todo(db.Model):
    Sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.String(500), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    completed = db.Column(db.Boolean, default=False)
    priority = db.Column(db.String(10), default='medium')  # 'low' | 'medium' | 'high'
    due_date = db.Column(db.Date, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    pomodoros = db.relationship('PomodoroLog', backref='todo', cascade='all, delete-orphan')

class PomodoroLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    todo_id = db.Column(db.Integer, db.ForeignKey('todo.Sno'), nullable=False)
    duration_minutes = db.Column(db.Integer, default=25)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route("/")
def landing():
    return render_template("landing.html")

@app.route("/app", methods=["GET", "POST"])
def dashboard():
    if request.method == "POST":
        priority = request.form.get('priority', 'medium')
        due_date_str = request.form.get('due_date', '')
        title = request.form.get('title', '').strip()
        desc = request.form.get('desc', '').strip()

        error = None
        if not title:
            error = "Task title cannot be empty."
        elif len(title) > 100:
            error = "Task title cannot exceed 100 characters."
        elif len(desc) > 500:
            error = "Task description cannot exceed 500 characters."

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                error = "Invalid due date format."

        if error:
            allTodo = Todo.query.order_by(Todo.date_created.desc()).all()
            total = len(allTodo)
            completed = len([t for t in allTodo if t.completed])
            today = datetime.now().strftime("%A %d %B, %Y")
            today_date = datetime.utcnow().date()
            return render_template("index.html",
                                   allTodo=allTodo,
                                   total=total,
                                   completed=completed,
                                   today=today,
                                   today_date=today_date,
                                   error=error,
                                   entered_title=request.form.get('title', ''),
                                   entered_desc=request.form.get('desc', ''),
                                   entered_priority=priority,
                                   entered_due_date=due_date_str)

        todo = Todo(title=title, desc=desc, priority=priority, due_date=due_date)
        db.session.add(todo)
        db.session.commit()
        return redirect("/app")

    allTodo = Todo.query.order_by(Todo.date_created.desc()).all()
    total = len(allTodo)
    completed = len([todo for todo in allTodo if todo.completed])
    today_date = datetime.utcnow().date()
    today = datetime.now().strftime("%A %d %B, %Y")
    return render_template("index.html", allTodo=allTodo, total=total, completed=completed, today=today, today_date=today_date)

@app.route("/edit/<int:Sno>", methods=["GET", "POST"])
def edit(Sno):
    todo = Todo.query.filter_by(Sno=Sno).first_or_404()
    if request.method == "POST":
        priority = request.form.get('priority', 'medium')
        due_date_str = request.form.get('due_date', '')
        title = request.form.get('title', '').strip()
        desc = request.form.get('desc', '').strip()

        error = None
        if not title:
            error = "Task title cannot be empty."
        elif len(title) > 100:
            error = "Task title cannot exceed 100 characters."
        elif len(desc) > 500:
            error = "Task description cannot exceed 500 characters."

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                error = "Invalid due date format."

        if error:
            return render_template("edit.html",
                                   todo=todo,
                                   error=error,
                                   entered_title=request.form.get('title', ''),
                                   entered_desc=request.form.get('desc', ''),
                                   entered_priority=priority,
                                   entered_due_date=due_date_str)

        todo.title = title
        todo.desc = desc
        todo.priority = priority
        todo.due_date = due_date
        db.session.commit()
        return redirect("/app")

    due_date_str = todo.due_date.strftime('%Y-%m-%d') if todo.due_date else ''
    return render_template("edit.html",
                           todo=todo,
                           entered_title=todo.title,
                           entered_desc=todo.desc,
                           entered_priority=todo.priority,
                           entered_due_date=due_date_str)

@app.route("/delete/<int:Sno>", methods=["POST"])
def delete(Sno):
    todo = Todo.query.filter_by(Sno=Sno).first_or_404()
    db.session.delete(todo)
    db.session.commit()
    return redirect("/app")

@app.route("/toggle/<int:Sno>", methods=["POST"])
def toggle(Sno):
    todo = Todo.query.filter_by(Sno=Sno).first_or_404()
    todo.completed = not todo.completed
    db.session.commit()
    return redirect("/app")

@app.route("/pomodoro/start/<int:Sno>", methods=["POST"])
def pomodoro_start(Sno):
    return {"status": "started", "todo_id": Sno}

@app.route("/pomodoro/log/<int:Sno>", methods=["POST"])
def pomodoro_log(Sno):
    todo = Todo.query.filter_by(Sno=Sno).first_or_404()
    log = PomodoroLog(todo_id=todo.Sno)
    db.session.add(log)
    db.session.commit()
    return {"status": "success", "pomodoros_count": len(todo.pomodoros)}

@app.route("/api/stats", methods=["GET"])
def stats():
    allTodo = Todo.query.all()
    total = len(allTodo)
    completed = len([t for t in allTodo if t.completed])
    incomplete = total - completed

    by_priority = {"high": 0, "medium": 0, "low": 0}
    for t in allTodo:
        p = t.priority.lower() if t.priority else 'medium'
        if p in by_priority:
            by_priority[p] += 1

    total_pomodoros = PomodoroLog.query.count()

    return {
        "total": total,
        "completed": completed,
        "incomplete": incomplete,
        "by_priority": by_priority,
        "total_pomodoros": total_pomodoros
    }

@app.errorhandler(500)
def internal_error(error):
    import traceback
    return "<pre>" + traceback.format_exc() + "</pre>", 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True)

