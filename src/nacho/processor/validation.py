from enum import StrEnum
from logging import getLogger

logger = getLogger(__name__)


class ValidationError(Exception):
    pass


class Violation(StrEnum):
    UNEXPECTED_RECORD_TYPE = "unexpected_record_type"
    INVALID_LINE_LENGTH = "invalid_line_length"
    PARSE_ERROR = "parse_error"


class ViolationAction(StrEnum):
    LOG = "log"
    ERROR = "error"


_DEFAULT_VALIDATION_CONFIG = {Violation.INVALID_LINE_LENGTH: ViolationAction.ERROR}


class Validation:
    def __init__(self, config: dict[Violation, ViolationAction] | None = None) -> None:
        self._config = config or _DEFAULT_VALIDATION_CONFIG

        self._violations = []

    def record_validation(self, violation: Violation, line: int | None = None, column: int | None = None) -> None:
        self._violations.append(violation)
        raise ValueError(violation.value)
