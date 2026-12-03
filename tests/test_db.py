import sqlite3

import pytest

from app import db

TABLES = {"services", "incidents", "participants", "updates", "actions",
          "timeline_entries", "postmortems"}


def _tables(conn):
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    return {r["name"] for r in rows}


def test_init_creates_all_tables(conn):
    assert TABLES <= _tables(conn)


def test_init_is_idempotent_and_keeps_data(conn):
    conn.execute("INSERT INTO services(name) VALUES ('x')")
    conn.commit()
    db.init_db(conn)
    assert conn.execute("SELECT COUNT(*) FROM services").fetchone()[0] == 1


def test_rows_are_dict_like_and_fk_enabled(conn):
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    assert conn.execute("SELECT 1 AS a").fetchone()["a"] == 1


def test_data_persists_across_connections(tmp_path):
    path = str(tmp_path / "p.db")
    c1 = db.get_conn(path)
    db.init_db(c1)
    c1.execute("INSERT INTO services(name) VALUES ('persist')")
    c1.commit()
    c1.close()
    c2 = db.get_conn(path)
    assert c2.execute("SELECT name FROM services").fetchone()["name"] == "persist"


def test_default_path_from_env(tmp_path, monkeypatch):
    path = tmp_path / "env.db"
    monkeypatch.setenv("INCIDENTHUB_DB", str(path))
    db.get_conn().close()
    assert path.exists()


def test_transaction_commits_and_rolls_back(conn):
    with db.transaction(conn):
        conn.execute("INSERT INTO services(name) VALUES ('ok')")
    with pytest.raises(RuntimeError):
        with db.transaction(conn):
            conn.execute("INSERT INTO services(name) VALUES ('gone')")
            raise RuntimeError
    names = [r["name"] for r in conn.execute("SELECT name FROM services")]
    assert names == ["ok"]


def _insert_incident(conn, severity="SEV1", status="investigating"):
    conn.execute(
        "INSERT INTO services(name) VALUES ('s')")
    return conn.execute(
        "INSERT INTO incidents(title, description, severity, status, service_id,"
        " created_at, last_update_at) VALUES ('t','d',?,?,1,'2026-01-01T00:00:00+00:00',"
        "'2026-01-01T00:00:00+00:00')", (severity, status)).lastrowid


def test_invalid_severity_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _insert_incident(conn, severity="SEV9")


def test_invalid_status_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _insert_incident(conn, status="exploded")


def test_invalid_role_rejected(conn):
    iid = _insert_incident(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO participants(incident_id,name,role,joined_at)"
                     " VALUES (?, 'a', 'boss', 'x')", (iid,))


def test_second_ic_rejected_at_db_level(conn):
    iid = _insert_incident(conn)
    sql = ("INSERT INTO participants(incident_id,name,role,joined_at)"
           " VALUES (?, ?, 'IC', 'x')")
    conn.execute(sql, (iid, "a"))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(sql, (iid, "b"))


def test_timeline_update_and_delete_blocked(conn):
    iid = _insert_incident(conn)
    conn.execute("INSERT INTO timeline_entries(incident_id,kind,actor,detail,created_at)"
                 " VALUES (?, 'created', 'a', 'd', 'x')", (iid,))
    with pytest.raises(sqlite3.DatabaseError):
        conn.execute("UPDATE timeline_entries SET detail='hacked'")
    with pytest.raises(sqlite3.DatabaseError):
        conn.execute("DELETE FROM timeline_entries")
