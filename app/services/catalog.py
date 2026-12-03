"""Service entity: create and list affected services."""
from app import db, rules
from app.errors import NotFoundError, ValidationError


def create_service(conn, name):
    name = rules.require_text(name, "name", 80)
    exists = conn.execute(
        "SELECT 1 FROM services WHERE name = ? COLLATE NOCASE", (name,)).fetchone()
    if exists:
        raise ValidationError(f"Service '{name}' already exists.", "name")
    with db.transaction(conn):
        return conn.execute("INSERT INTO services(name) VALUES (?)", (name,)).lastrowid


def list_services(conn):
    return conn.execute("SELECT * FROM services ORDER BY name COLLATE NOCASE").fetchall()


def get_service(conn, service_id):
    row = conn.execute("SELECT * FROM services WHERE id = ?", (service_id,)).fetchone()
    if row is None:
        raise NotFoundError(f"Service {service_id} not found.")
    return row
