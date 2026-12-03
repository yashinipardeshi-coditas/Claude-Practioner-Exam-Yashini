from app.errors import ConflictError, NotFoundError, ValidationError


def test_all_are_exceptions():
    for cls in (ValidationError, NotFoundError, ConflictError):
        assert issubclass(cls, Exception)


def test_validation_error_keeps_field():
    e = ValidationError("bad", field="title")
    assert e.field == "title"
    assert "bad" in str(e)
