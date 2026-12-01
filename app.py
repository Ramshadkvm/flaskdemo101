from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from flask import Flask, jsonify, redirect, render_template, request, url_for, flash


@dataclass
class TaskItem:
    id: int
    title: str
    category: str
    priority: str
    completed: bool
    created_at: str


VALID_PRIORITIES = {"low", "medium", "high"}
VALID_CATEGORIES = {"General", "Work", "Personal", "Learning"}


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-secret-key-change-in-production"

    # In-memory store seeded with sample items so the UI looks populated on first launch.
    tasks: list[TaskItem] = [
        TaskItem(
            id=1,
            title="Review project architecture and routes",
            category="Work",
            priority="high",
            completed=True,
            created_at="2026-12-01 09:00",
        ),
        TaskItem(
            id=2,
            title="Customize UI theme and responsive layout",
            category="General",
            priority="medium",
            completed=False,
            created_at="2026-12-01 10:15",
        ),
        TaskItem(
            id=3,
            title="Write automated tests for Flask endpoints",
            category="Learning",
            priority="low",
            completed=False,
            created_at="2026-12-01 11:30",
        ),
    ]
    next_id = 4

    def find_task(task_id: int) -> TaskItem | None:
        return next((item for item in tasks if item.id == task_id), None)

    def add_task(title: str, category: str = "General", priority: str = "medium") -> TaskItem:
        nonlocal next_id
        clean_title = title.strip()
        clean_category = category if category in VALID_CATEGORIES else "General"
        clean_priority = priority.lower() if priority.lower() in VALID_PRIORITIES else "medium"
        item = TaskItem(
            id=next_id,
            title=clean_title,
            category=clean_category,
            priority=clean_priority,
            completed=False,
            created_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
        )
        next_id += 1
        tasks.insert(0, item)
        return item

    @app.get("/")
    def index():
        status_filter = request.args.get("status", "all")
        query = request.args.get("q", "").strip().lower()

        filtered = tasks
        if status_filter == "active":
            filtered = [t for t in filtered if not t.completed]
        elif status_filter == "completed":
            filtered = [t for t in filtered if t.completed]

        if query:
            filtered = [
                t
                for t in filtered
                if query in t.title.lower() or query in t.category.lower()
            ]

        total_count = len(tasks)
        completed_count = sum(1 for t in tasks if t.completed)
        active_count = total_count - completed_count

        return render_template(
            "index.html",
            tasks=filtered,
            status_filter=status_filter,
            query=request.args.get("q", ""),
            total_count=total_count,
            completed_count=completed_count,
            active_count=active_count,
            categories=sorted(VALID_CATEGORIES),
        )

    @app.get("/about")
    def about():
        return render_template("about.html")

    @app.post("/tasks")
    def create_task_form():
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "General")
        priority = request.form.get("priority", "medium")

        if not title:
            flash("Please enter a task title before adding.", "error")
            return redirect(url_for("index"))

        add_task(title=title, category=category, priority=priority)
        flash("Task added successfully.", "success")
        return redirect(url_for("index"))

    @app.post("/tasks/<int:task_id>/toggle")
    def toggle_task_form(task_id: int):
        item = find_task(task_id)
        if item is not None:
            item.completed = not item.completed
        return redirect(url_for("index", status=request.args.get("status", "all")))

    @app.post("/tasks/<int:task_id>/delete")
    def delete_task_form(task_id: int):
        item = find_task(task_id)
        if item is not None:
            tasks.remove(item)
            flash("Task deleted.", "info")
        return redirect(url_for("index", status=request.args.get("status", "all")))

    @app.get("/api/tasks")
    def api_list_tasks():
        return jsonify([asdict(t) for t in tasks])

    @app.post("/api/tasks")
    def api_create_task():
        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title", "")).strip()
        if not title:
            return jsonify({"error": "Title is required."}), 400
        item = add_task(
            title=title,
            category=str(payload.get("category", "General")),
            priority=str(payload.get("priority", "medium")),
        )
        return jsonify(asdict(item)), 201

    @app.post("/api/tasks/<int:task_id>/toggle")
    def api_toggle_task(task_id: int):
        item = find_task(task_id)
        if item is None:
            return jsonify({"error": "Task not found."}), 404
        item.completed = not item.completed
        return jsonify(asdict(item))

    @app.delete("/api/tasks/<int:task_id>")
    def api_delete_task(task_id: int):
        item = find_task(task_id)
        if item is None:
            return jsonify({"error": "Task not found."}), 404
        tasks.remove(item)
        return jsonify({"deleted": task_id})

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
