from collections.abc import Iterable

from nacho.model.constant import RECORD_SIZE, RecordTypeCode
from nacho.model.record import Record
from nacho.processor.parser import Parser
from nacho.processor.util import read_record, write_record
from nacho.processor.validation import Validation, ValidationError, Violation

_FILLER = b"9" * RECORD_SIZE


class Processor:
    def __init__(self) -> None:
        self._validation = Validation()

    def parse_lines(self, lines: Iterable[bytes]) -> Iterable[Record]:
        parser = Parser()

        for line_number, line in enumerate(lines, start=1):
            if len(line) != RECORD_SIZE:
                self._validation.record_validation(Violation.INVALID_LINE_LENGTH, line_number)

            if parser.eof is True and line == _FILLER:
                continue

            try:
                new_record_type = RecordTypeCode(line[0] - 48)
                record_class = parser.get_record_class(new_record_type)
                record = read_record(line, record_class)
                parser.handle_record(record)
            except Exception as e:
                raise ValidationError(f"Error parsing line {line_number}") from e

            yield record

    def write_lines(self, records: Iterable[Record]) -> Iterable[bytes]:
        line_count = 0
        for record in records:
            yield write_record(record)
            line_count += 1

        for _ in range(10 - (line_count % 10)):
            yield _FILLER
