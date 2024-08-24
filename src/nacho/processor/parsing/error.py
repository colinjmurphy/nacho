from enum import Enum
from typing import Any

from nacho.model.constant import RECORD_SIZE


class ValidationError(Exception):
    pass


class InvalidRecordSize(ValidationError):
    def __init__(self, actual_size: int) -> None:
        super().__init__(f"Invalid record size: {actual_size}. Valid value is {RECORD_SIZE}")


class InvalidFieldValue(ValidationError):
    def __init__(self, field_name: str, value: Any) -> None:  # noqa: ANN401
        super().__init__(f"Invalid value {value} for field {field_name}.")


class UnreadableFieldValue(ValidationError):
    def __init__(self, field_name: str, value: bytes) -> None:
        super().__init__(f"Unreadable value {value} for field {field_name}.")


class InvalidEnumValue(ValidationError):
    def __init__(self, enum: type[Enum], actual_code: str | int) -> None:
        super().__init__(
            f"Unrecognized value for {enum}: {actual_code}. Valid values are: {", ".join(r.value for r in enum)}."
        )


class UnexpectedPadding(ValidationError):
    def __init__(self) -> None:
        super().__init__("Unexpected padding found")
