"""Safe validation for conventional email addresses."""

import re


EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*@"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)


def safe_email_validator(value: object) -> bool:
    """Return whether *value* is a safely validated conventional email address."""
    if not isinstance(value, str) or len(value) > 254:
        return False

    local_part, separator, _ = value.partition("@")
    return (
        separator == "@"
        and 0 < len(local_part) <= 64
        and EMAIL_PATTERN.fullmatch(value) is not None
    )


if __name__ == "__main__":
    assert safe_email_validator("ada.lovelace@example.com")
    assert safe_email_validator("name+tag@example.co.uk")
    assert not safe_email_validator("missing-at.example.com")
    assert not safe_email_validator(".name@example.com")
    assert not safe_email_validator("name..tag@example.com")
    assert not safe_email_validator("name@-example.com")
    assert not safe_email_validator("name@example")
    assert not safe_email_validator(None)