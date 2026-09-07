"""Fast validation for conventional email addresses."""

import re


EMAIL_PATTERN = re.compile(
	r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
	r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
	r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)


def is_valid_email(value: str) -> bool:
	"""Return whether *value* is a conventional email address."""
	return len(value) <= 254 and EMAIL_PATTERN.fullmatch(value) is not None


if __name__ == "__main__":
	assert is_valid_email("ada.lovelace@example.com")
	assert is_valid_email("name+tag@example.co.uk")
	assert not is_valid_email("missing-at.example.com")
	assert not is_valid_email("name@-example.com")
	assert not is_valid_email("name@example")
