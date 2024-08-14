from collections.abc import Iterable

from nacho.constant import RecordTypeCode, StandardEntryClassCode
from nacho.model import ARCDetailRecord, BatchControl, BatchHeader, FileControl, FileHeader, PPDDetailRecord
from nacho.validation import Validation, Violation

_PARSE_MAP = {
    None: {RecordTypeCode.FILE_HEADER},
    RecordTypeCode.FILE_HEADER: {RecordTypeCode.BATCH_HEADER, RecordTypeCode.FILE_CONTROL},
    RecordTypeCode.BATCH_HEADER: {RecordTypeCode.ENTRY_DETAIL, RecordTypeCode.BATCH_CONTROL},
    RecordTypeCode.ENTRY_DETAIL: {RecordTypeCode.ENTRY_DETAIL, RecordTypeCode.BATCH_CONTROL},
    RecordTypeCode.BATCH_CONTROL: {RecordTypeCode.BATCH_HEADER, RecordTypeCode.FILE_CONTROL},
    RecordTypeCode.FILE_CONTROL: {},
}


class Parser:
    def __init__(self):
        self._validation = Validation()

    def parse_file(self, lines: Iterable[bytes]):
        current_record_type = None
        current_entry_class = None

        for line_number, line in enumerate(lines):
            if len(line) != 94:
                self._validation.record_validation(Violation.INVALID_LINE_LENGTH, line_number)

            new_record_type = RecordTypeCode(line[0])
            if new_record_type not in _PARSE_MAP[current_record_type]:
                self._validation.record_validation(Violation.UNEXPECTED_RECORD_TYPE, line_number)
            current_record_type = new_record_type

            match current_record_type, current_entry_class:
                case (RecordTypeCode.FILE_HEADER, None):
                    record = FileHeader.from_line(line)

                case (RecordTypeCode.BATCH_HEADER, None):
                    record = BatchHeader.from_line(line)
                    current_entry_class = record.standard_entry_class_code

                case (RecordTypeCode.BATCH_CONTROL, _):
                    record = BatchControl.from_line(line)
                    current_entry_class = None

                case (RecordTypeCode.FILE_CONTROL, None):
                    record = FileControl.from_line(line)

                case (RecordTypeCode.ENTRY_DETAIL, StandardEntryClassCode.ARC):
                    record = ARCDetailRecord.from_line(line)

                case (RecordTypeCode.ENTRY_DETAIL, StandardEntryClassCode.PPD):
                    record = PPDDetailRecord.from_line(line)
