def display_label(text: str) -> str:
    """Trim a display label; use the fallback if it is blank."""
    return text.strip() if text else "(ohne Titel)"
