from enum import Enum

from nacho.model.constant import RECORD_SIZE


class ValidationError(Exception):
    pass


class InvalidRecordSize(ValidationError):
    def __init__(self, actual_size: int) -> None:
        super().__init__(f"Invalid record size: {actual_size}. Valid value is {RECORD_SIZE}")


class UnrecognizedEnumValue(ValidationError):
    def __init__(self, enum: type[Enum], actual_code: str | int) -> None:
        super().__init__(
            f"Unrecognized value for {enum}: {actual_code}. Valid values are: {", ".join(r.value for r in enum)}."
        )


class UnexpectedPadding(ValidationError):
    def __init__(self) -> None:
        super().__init__("Unexpected padding found")
