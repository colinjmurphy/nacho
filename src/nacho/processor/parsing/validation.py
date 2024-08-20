from nacho.processor.parsing.error import ValidationError


class Validation:
    def __init__(self) -> None:
        self._errors = []

    def handle(self, error: ValidationError) -> None:
        self._errors.append(error)
        raise error
