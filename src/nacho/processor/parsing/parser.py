from collections.abc import Iterable, Iterator

from nacho.model.constant import (
    PADDING_RECORD,
    RECORD_SIZE,
    RecordTypeCode,
    StandardEntryClassCode,
)
from nacho.model.record import (
    BaseAddendaRecord,
    BaseDetailRecord,
    BatchControl,
    BatchHeader,
    FileControl,
    FileHeader,
    Record,
)
from nacho.processor.parsing.constant import (
    PARSE_MAP,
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
            self._validate_record(record)

            yield record

    def _infer_record_class(self, line: bytes) -> type[Record] | None:
        if len(line) != RECORD_SIZE:
            self._handle_error(InvalidRecordSize(len(line)))
            return None

        if line == PADDING_RECORD:
            if (
                self._context.file.remaining_padding_records is not None
                and self._context.file.remaining_padding_records > 0
            ):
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

    def _validate_record(self, record: Record) -> None:
        expected_type_codes = self._get_expected_record_type_codes()
        if record.record_type_code not in expected_type_codes:
            raise ValidationError("Unexpected record type")

        match record.record_type_code:
            case RecordTypeCode.FILE_HEADER:
                assert isinstance(record, FileHeader)
                self._context.update_from_file_header(record)

            case RecordTypeCode.FILE_CONTROL:
                assert isinstance(record, FileControl)
                self._context.update_from_file_control(record)

                self._context.file.remaining_padding_records = 10 - (self._context.file.block_count % 10)

            case RecordTypeCode.BATCH_HEADER:
                assert isinstance(record, BatchHeader)
                self._context.update_from_batch_header(record)

            case RecordTypeCode.BATCH_CONTROL:
                assert isinstance(record, BatchControl)
                self._context.validate_batch_control(record)

            case RecordTypeCode.ENTRY_DETAIL:
                assert isinstance(record, BaseDetailRecord)
                self._context.update_from_detail(record)

                if record.addenda_record_indicator and (
                    self._context.detail.mandatory_addenda + self._context.detail.optional_addenda == 0
                ):
                    raise ValueError("Addenda found, but no addenda are allowed")

            case RecordTypeCode.ADDENDA:
                assert isinstance(record, BaseAddendaRecord)
                self._context.update_from_addenda(record)

    def _get_expected_record_type_codes(self) -> set[RecordTypeCode]:
        if self._context.detail and self._context.detail.mandatory_addenda > 0:
            return {RecordTypeCode.ADDENDA}
        elif self._context.detail and self._context.detail.optional_addenda > 0:
            return {
                RecordTypeCode.ADDENDA,
                RecordTypeCode.ENTRY_DETAIL,
                RecordTypeCode.BATCH_CONTROL,
            }
        else:
            return PARSE_MAP[self._context.record_type]

    def _handle_error(self, error: ValidationError) -> None:
        raise error
