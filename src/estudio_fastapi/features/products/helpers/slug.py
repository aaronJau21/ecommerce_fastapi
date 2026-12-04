import re
import unicodedata


def create_slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("utf-8")
    return  re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")