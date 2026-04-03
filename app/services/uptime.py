from time import monotonic


SERVER_START_TIME = monotonic()


def uptime_seconds() -> int:
    return int(monotonic() - SERVER_START_TIME)