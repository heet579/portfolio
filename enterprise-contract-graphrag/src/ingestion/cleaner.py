import re
import unicodedata


def clean_contract_text(value: str) -> str:
    """Normalize encoding and layout noise without rewriting legal language."""
    value = unicodedata.normalize("NFKC", value).replace("\ufeff", "")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"[ \t\f\v]+", " ", value)
    value = re.sub(r" *\n *", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()
