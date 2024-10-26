from enum import Enum
from typing import Any

from nacho.model.constant import RECORD_SIZE


class ValidationError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message


class InvalidRecordSizeError(ValidationError):
    def __init__(self, actual_size: int) -> None:
        super().__init__(f"Invalid record size: {actual_size}. Valid value is {RECORD_SIZE}")


class InvalidEnumValueError(ValidationError):
    def __init__(self, enum: type[Enum], actual_code: str | int) -> None:
        super().__init__(
            f"Unrecognized value for {enum}: {actual_code}. Valid values are: {", ".join(r.value for r in enum)}."
        )


class UnexpectedPaddingError(ValidationError):
    def __init__(self) -> None:
        super().__init__("Unexpected padding found")


class FieldError(ValidationError):
    position: tuple[int, int]


class InvalidFieldValueError(FieldError):
    def __init__(self, field_name: str, value: Any, position: tuple[int, int]) -> None:  # noqa: ANN401
        super().__init__(f"Invalid value {value} for field {field_name}")
        self.position = position


class UnreadableFieldValueError(FieldError):
    def __init__(self, field_name: str, value: bytes, position: tuple[int, int]) -> None:
        super().__init__(f"Unreadable value {value} for field {field_name}")
        self.position = position
