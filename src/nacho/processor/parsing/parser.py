from collections.abc import Iterable, Iterator

from nacho.model.constant import (
    PADDING_RECORD,
    RECORD_SIZE,
    RecordTypeCode,
    StandardEntryClassCode,
)
from nacho.model.record import (
    Record,
)
from nacho.processor.parsing.error import (
    InvalidEnumValue,
    InvalidRecordSize,
    UnexpectedPadding,
    ValidationError,
)
from nacho.processor.parsing.model import ParseContext
from nacho.processor.parsing.util import get_record_class, parse_record


def default_error_handler(error: ValidationError) -> None:
    raise error


class Parser:
    def __init__(self) -> None:
        self._context = ParseContext()

    def parse_lines(self, lines: Iterable[bytes]) -> Iterator[Record]:
        for line in lines:
            record_class = self._infer_record_class(line)
            if record_class is None:
                continue

            record = parse_record(line, record_class)
            self._context.update(record)

            yield record

    def _infer_record_class(self, line: bytes) -> type[Record] | None:
        if len(line) != RECORD_SIZE:
            self._handle_error(InvalidRecordSize(len(line)))
            return None

        if line == PADDING_RECORD:
            if self._context.file is not None and self._context.file.remaining_padding_records > 0:
                self._context.file.remaining_padding_records -= 1
            else:
                self._handle_error(UnexpectedPadding())
            return None

        record_type_value = line[0] - 48  # converts ascii number to int
        if record_type_value not in RecordTypeCode:
            self._handle_error(InvalidEnumValue(RecordTypeCode, line[0]))
            return None

        record_type_code = RecordTypeCode(record_type_value)

        if record_type_code is RecordTypeCode.BATCH_HEADER:
            entry_class_value = line[50:53].decode("ascii")
            if entry_class_value not in StandardEntryClassCode:
                self._handle_error(InvalidEnumValue(StandardEntryClassCode, entry_class_value))
                return None
            entry_class_code = StandardEntryClassCode(entry_class_value)
        elif self._context.batch:
            entry_class_code = self._context.batch.entry_class
        else:
            entry_class_code = None

        return get_record_class(record_type_code, entry_class_code)

    def _handle_error(self, error: ValidationError) -> None:
        raise error
