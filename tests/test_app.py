import pytest
from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_index_renders_dashboard_ui(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Workspace Tasks" in html
    assert "Add a Task" in html
    assert "Review project architecture and routes" in html


def test_about_page_renders(client):
    response = client.get("/about")
    assert response.status_code == 200
    assert "About TaskFlow" in response.get_data(as_text=True)


def test_create_toggle_and_delete_task_via_form(client):
    create_resp = client.post(
        "/tasks",
        data={"title": "Ship release", "category": "Work", "priority": "high"},
        follow_redirects=True,
    )
    assert create_resp.status_code == 200
    assert "Ship release" in create_resp.get_data(as_text=True)

    # New task gets id=4 (seeded tasks are 1..3)
    toggle_resp = client.post("/tasks/4/toggle", follow_redirects=True)
    assert toggle_resp.status_code == 200

    completed_resp = client.get("/?status=completed")
    assert "Ship release" in completed_resp.get_data(as_text=True)

    delete_resp = client.post("/tasks/4/delete", follow_redirects=True)
    assert delete_resp.status_code == 200
    assert "Ship release" not in delete_resp.get_data(as_text=True)


def test_empty_form_title_shows_error_flash(client):
    resp = client.post("/tasks", data={"title": "   "}, follow_redirects=True)
    assert resp.status_code == 200
    assert "Please enter a task title before adding." in resp.get_data(as_text=True)


def test_api_crud_flow(client):
    list_resp = client.get("/api/tasks")
    assert list_resp.status_code == 200
    assert len(list_resp.get_json()) == 3

    bad_resp = client.post("/api/tasks", json={"title": ""})
    assert bad_resp.status_code == 400

    create_resp = client.post(
        "/api/tasks",
        json={"title": "API task", "category": "General", "priority": "low"},
    )
    assert create_resp.status_code == 201
    created = create_resp.get_json()
    task_id = created["id"]
    assert created["completed"] is False

    toggle_resp = client.post(f"/api/tasks/{task_id}/toggle")
    assert toggle_resp.status_code == 200
    assert toggle_resp.get_json()["completed"] is True

    delete_resp = client.delete(f"/api/tasks/{task_id}")
    assert delete_resp.status_code == 200
    assert delete_resp.get_json() == {"deleted": task_id}

    missing_resp = client.delete(f"/api/tasks/{task_id}")
    assert missing_resp.status_code == 404
