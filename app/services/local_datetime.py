from datetime import datetime


def current_local_datetime_iso() -> str:
    return datetime.now().isoformat()
