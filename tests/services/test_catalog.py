import pytest

from app.errors import NotFoundError, ValidationError
from app.services import catalog


def test_create_and_list_sorted(conn):
    catalog.create_service(conn, "zeta")
    catalog.create_service(conn, "alpha")
    assert [s["name"] for s in catalog.list_services(conn)] == ["alpha", "zeta"]


def test_duplicate_case_insensitive_rejected(conn):
    catalog.create_service(conn, "API")
    with pytest.raises(ValidationError):
        catalog.create_service(conn, "api")


@pytest.mark.parametrize("name", ["", "   ", "x" * 81])
def test_invalid_name_rejected(conn, name):
    with pytest.raises(ValidationError):
        catalog.create_service(conn, name)


def test_get_service(conn):
    sid = catalog.create_service(conn, "db")
    assert catalog.get_service(conn, sid)["name"] == "db"
    with pytest.raises(NotFoundError):
        catalog.get_service(conn, 999)
