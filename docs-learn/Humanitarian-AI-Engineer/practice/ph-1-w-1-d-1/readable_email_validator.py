"""Readable validation for conventional email addresses."""


ALLOWED_LOCAL_CHARACTERS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&'*+-/=?^_`{|}~.")


def has_valid_local_part(local_part: str) -> bool:
    """Return whether the local part follows conventional dot rules."""
    return (
        0 < len(local_part) <= 64
        and not local_part.startswith(".")
        and not local_part.endswith(".")
        and ".." not in local_part
        and all(character in ALLOWED_LOCAL_CHARACTERS for character in local_part)
    )


def has_valid_domain_label(label: str) -> bool:
    """Return whether a single domain label is valid."""
    return (
        0 < len(label) <= 63
        and label[0].isalnum()
        and label[-1].isalnum()
        and all(character.isalnum() or character == "-" for character in label)
    )


def has_valid_domain(domain: str) -> bool:
    """Return whether the domain has valid dot-separated labels."""
    labels = domain.split(".")
    return len(labels) >= 2 and all(has_valid_domain_label(label) for label in labels)


def readable_email_validator(value: object) -> bool:
    """Return whether *value* is a conventional email address."""
    if not isinstance(value, str) or not value.isascii() or len(value) > 254:
        return False

    local_part, separator, domain = value.partition("@")
    return separator == "@" and has_valid_local_part(local_part) and has_valid_domain(domain)


if __name__ == "__main__":
    assert readable_email_validator("ada.lovelace@example.com")
    assert readable_email_validator("name+tag@example.co.uk")
    assert not readable_email_validator("missing-at.example.com")
    assert not readable_email_validator(".name@example.com")
    assert not readable_email_validator("name..tag@example.com")
    assert not readable_email_validator("name@-example.com")
    assert not readable_email_validator("name@example")
    assert not readable_email_validator(None)