from datetime import datetime, timedelta

from app.services.local_datetime import current_local_datetime_iso


def test_current_local_datetime_iso_returns_parseable_iso_string() -> None:
    parsed = datetime.fromisoformat(current_local_datetime_iso())
    assert isinstance(parsed, datetime)


def test_current_local_datetime_iso_is_within_tolerance() -> None:
    window_start = datetime.now()
    parsed = datetime.fromisoformat(current_local_datetime_iso())
    window_end = datetime.now()

    tolerance = timedelta(seconds=2)
    assert window_start - tolerance <= parsed <= window_end + tolerance
