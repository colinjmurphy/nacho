from collections.abc import Callable
from enum import IntEnum
from logging import getLogger

from nacho.processor.error.exception import ValidationError

logger = getLogger(__name__)

ErrorHandler = Callable[[ValidationError], None]


class ErrorAction(IntEnum):
    IGNORE = 0
    WARN = 1
    RAISE = 2


def raise_on_error(error: ValidationError) -> None:
    raise error


class ConfigurableErrorHandler:
    def __init__(self, error_action_map: dict[type[ValidationError], ErrorAction]) -> None:
        self.error_action_map = error_action_map

    def __call__(self, error: ValidationError) -> None:
        action = self.error_action_map.get(type(error), ErrorAction.RAISE)

        match action:
            case ErrorAction.IGNORE:
                pass
            case ErrorAction.WARN:
                logger.warning(error.message)
            case ErrorAction.RAISE:
                raise error
