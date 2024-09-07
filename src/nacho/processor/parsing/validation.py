from nacho.processor.parsing.error import ValidationError


class Validation:
    def __init__(self) -> None:
        self._errors = []

    def handle(
        self, error: ValidationError, line_number: int | None = None, position: tuple[int, int] | None = None
    ) -> None:
        self._errors.append((error, line_number, position))
        raise error
