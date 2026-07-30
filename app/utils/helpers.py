import re
from datetime import datetime


def slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]", "_", text).strip("_").lower()


def format_date(date_str: str | None) -> str:
    if not date_str:
        return ""
    return date_str[:19].replace("T", " ")
