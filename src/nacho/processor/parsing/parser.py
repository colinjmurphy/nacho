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
from nacho.processor.error.exception import (
    InvalidEnumValueError,
    InvalidRecordSizeError,
)
from nacho.processor.error.handler import raise_on_error
from nacho.processor.parsing.context import ParseContext
from nacho.processor.parsing.util import get_record_class, parse_record


class Parser:
    def __init__(self) -> None:
        self._context = ParseContext()
        self._error_handler = raise_on_error

    def parse_lines(self, lines: Iterable[bytes]) -> Iterator[Record]:
        for line in lines:
            if len(line) != RECORD_SIZE:
                self._error_handler(InvalidRecordSizeError(len(line)))
            elif line == PADDING_RECORD:
                self._context.update_from_padding()
            else:
                record_class = self._infer_record_class(line)
                if record_class is None:
                    continue

                record = parse_record(line, record_class)
                self._context.update(record)

                yield record

        self._context.validate()

    def _infer_record_class(self, line: bytes) -> type[Record] | None:
        record_type_value = line[0] - 48  # converts ascii number to int
        if record_type_value not in RecordTypeCode:
            self._error_handler(InvalidEnumValueError(RecordTypeCode, line[0]))
            return None

        record_type_code = RecordTypeCode(record_type_value)

        if record_type_code is RecordTypeCode.BATCH_HEADER:
            entry_class_value = line[50:53].decode("ascii")
            if entry_class_value not in StandardEntryClassCode:
                self._error_handler(InvalidEnumValueError(StandardEntryClassCode, entry_class_value))
                return None
            entry_class_code = StandardEntryClassCode(entry_class_value)
        elif self._context.batch:
            entry_class_code = self._context.batch.entry_class
        else:
            entry_class_code = None

        return get_record_class(record_type_code, entry_class_code)
