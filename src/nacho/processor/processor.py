from collections.abc import Iterable
from dataclasses import dataclass
from io import BytesIO

from nacho.model.constant import RECORD_SIZE, RecordTypeCode, StandardEntryClassCode
from nacho.model.record import BatchControl, BatchHeader, FileControl, FileHeader, PPDDetailRecord, Record
from nacho.processor.util import read_record, write_record
from nacho.processor.validation import Validation, ValidationError, Violation

_FILLER = b'9' * RECORD_SIZE

_PARSE_MAP: dict[RecordTypeCode | None, set[RecordTypeCode]] = {
    None: {RecordTypeCode.FILE_HEADER},
    RecordTypeCode.FILE_HEADER: {RecordTypeCode.BATCH_HEADER, RecordTypeCode.FILE_CONTROL},
    RecordTypeCode.BATCH_HEADER: {RecordTypeCode.ENTRY_DETAIL, RecordTypeCode.BATCH_CONTROL},
    RecordTypeCode.ENTRY_DETAIL: {RecordTypeCode.ENTRY_DETAIL, RecordTypeCode.BATCH_CONTROL},
    RecordTypeCode.BATCH_CONTROL: {RecordTypeCode.BATCH_HEADER, RecordTypeCode.FILE_CONTROL},
    RecordTypeCode.FILE_CONTROL: set(),
}

_ENTRY_CLASS_MAP = {
    StandardEntryClassCode.PPD: PPDDetailRecord,
}


@dataclass
class ParseState:
    current_record_type_code: RecordTypeCode | None = None
    current_entry_class_code: StandardEntryClassCode | None = None
    eof: bool = False
    line_count: int = 0


class Processor:
    def __init__(self):
        self._validation = Validation()

    def parse_lines(self, lines: Iterable[bytes]) -> Iterable[Record]:
        state = ParseState()

        for line_number, line in enumerate(lines):
            if len(line) != RECORD_SIZE:
                self._validation.record_validation(Violation.INVALID_LINE_LENGTH, line_number)

            if state.eof and line == _FILLER:
                continue

            new_record_type = RecordTypeCode(line[0] - 48)
            if new_record_type not in _PARSE_MAP[state.current_record_type_code]:
                self._validation.record_validation(Violation.UNEXPECTED_RECORD_TYPE, line_number)
            state.current_record_type_code = new_record_type

            try:
                match state.current_record_type_code:
                    case (RecordTypeCode.FILE_HEADER):
                        record = read_record(line, FileHeader)

                    case (RecordTypeCode.BATCH_HEADER):
                        record = read_record(line, BatchHeader)
                        state.current_entry_class_code = record.standard_entry_class_code

                    case (RecordTypeCode.BATCH_CONTROL):
                        record = read_record(line, BatchControl)
                        state.current_entry_class_code = None

                    case (RecordTypeCode.FILE_CONTROL):
                        record = read_record(line, FileControl)
                        state.eof = True

                    case (RecordTypeCode.ENTRY_DETAIL):
                        record = read_record(line, _ENTRY_CLASS_MAP[state.current_entry_class_code])

                    case _:
                        raise ValueError(f"Unexpected record type: {state.current_record_type_code}")

                yield record
            except ValidationError:
                self._validation.record_validation(Violation.PARSE_ERROR, line_number)

    def write_lines(self, records: Iterable[Record]) -> bytes:
        buffer = BytesIO()

        line_count = 0
        for record in records:
            buffer.write(write_record(record))
            buffer.write(b'\n')
            line_count += 1

        for _ in range(10 - (line_count % 10)):
            buffer.write(_FILLER)
            buffer.write(b'\n')

        return buffer.getvalue()[:-1]
