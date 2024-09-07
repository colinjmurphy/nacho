from collections.abc import Iterable, Iterator
from dataclasses import fields
from enum import Enum
from typing import get_args

from nacho.model.constant import (
    PADDING_RECORD,
    RECORD_SIZE,
    RecordTypeCode,
    StandardEntryClassCode,
)
from nacho.model.record import (
    BaseDetailRecord,
    BatchHeader,
    Record,
)
from nacho.processor.parsing.constant import (
    ADDENDA_CLASS_MAP,
    ADDENDA_COUNT_MAP,
    BATCH_CLASS_MAP,
    DETAIL_CLASS_MAP,
    PARSE_MAP,
    RECORD_CLASS_MAP,
)
from nacho.processor.parsing.error import (
    InvalidEnumValue,
    InvalidFieldValue,
    InvalidRecordSize,
    UnexpectedPadding,
    UnreadableFieldValue,
    ValidationError,
)
from nacho.processor.parsing.model import ParseContext
from nacho.processor.util import get_literal_values, get_types


class Parser:
    def __init__(self) -> None:
        self._context = ParseContext()

    def parse_lines(self, lines: Iterable[bytes]) -> Iterator[Record]:
        for line in lines:
            self._context.line_data = line
            self._context.line_number += 1

            record_type_code = self._extract_record_type_code(line)
            if record_type_code is None:
                continue

            if record_type_code is RecordTypeCode.BATCH_HEADER:
                self._context.current_entry_class = self._extract_entry_class_code(line)

            record_class = self._get_record_class(record_type_code, self._context.current_entry_class)
            record = self.parse_record(line, record_class)
            self.handle_record(record)

            yield record

    def _extract_record_type_code(self, line: bytes) -> RecordTypeCode | None:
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

        return RecordTypeCode(record_type_value)

    def _extract_entry_class_code(self, line: bytes) -> StandardEntryClassCode | None:
        entry_class_value = line[50:53].decode("ascii")
        if entry_class_value not in StandardEntryClassCode:
            self._handle_error(InvalidEnumValue(StandardEntryClassCode, entry_class_value))
            return None

        return StandardEntryClassCode(entry_class_value)

    def parse_record[T: Record](self, record_bytes: bytes, record_type: type[T]) -> T:
        _UNSET = object()
        record_dict = {}

        for field in fields(record_type):
            annotation, field_format = get_args(field.type)

            self._context.line_position = field_format.position

            field_value = record_bytes[field_format.position[0] : field_format.position[1]]
            final_value = _UNSET

            try:
                read_value = field_format.converter.read(field_value)
            except Exception:
                self._handle_error(UnreadableFieldValue(field.name, field_value))
                continue

            annotation_types = get_types(annotation)
            for annotation_type in annotation_types:
                if literal_values := get_literal_values(annotation_type):
                    for literal_value in literal_values:
                        if literal_value == read_value:
                            # works for enums too
                            final_value = literal_value
                            break
                elif isinstance(read_value, annotation_type):
                    final_value = read_value
                    break
                elif issubclass(annotation_type, Enum) and read_value in annotation_type:
                    # matches enum
                    final_value = annotation_type(read_value)
                    break

            if final_value is _UNSET:
                self._handle_error(InvalidFieldValue(field.name, read_value))
                continue

            record_dict[field.name] = final_value

        return record_type(**record_dict)

    def _handle_error(self, error: ValidationError) -> None:
        self._context.errors.handle(error, self._context.line_number, self._context.line_position)

    def _get_record_class(self, record_type_code: RecordTypeCode, entry_class: StandardEntryClassCode) -> type[Record]:
        if record_type_code is RecordTypeCode.ENTRY_DETAIL:
            # appears to be a one-to-one mapping between entry class and structure
            return DETAIL_CLASS_MAP[entry_class]
        elif record_type_code is RecordTypeCode.ADDENDA:
            # this will be complicated by IAT's multiple addenda types
            return ADDENDA_CLASS_MAP[entry_class]
        elif record_type_code is RecordTypeCode.BATCH_HEADER:
            # more than one type of batch header record
            return BATCH_CLASS_MAP.get(entry_class, BatchHeader)
        else:
            return RECORD_CLASS_MAP[record_type_code]

    def handle_record(self, record: Record) -> None:
        if record.record_type_code not in self._get_expected_record_type_codes():
            raise ValidationError("Unexpected record type")

        if record.record_type_code is not RecordTypeCode.ADDENDA:
            if self._context.record.remaining_mandatory_addenda != 0:
                raise ValueError("Missing mandatory addenda")
            self._context.record.remaining_mandatory_addenda, self._context.record.remaining_optional_addenda = 0, 0

        match record.record_type_code:
            case RecordTypeCode.BATCH_HEADER:
                assert isinstance(record, BatchHeader)
                self._context.current_entry_class = record.standard_entry_class_code

            case RecordTypeCode.BATCH_CONTROL:
                self._context.current_entry_class = None

            case RecordTypeCode.ENTRY_DETAIL:
                assert isinstance(record, BaseDetailRecord)
                if record.addenda_record_indicator:
                    (
                        self._context.record.remaining_mandatory_addenda,
                        self._context.record.remaining_optional_addenda,
                    ) = ADDENDA_COUNT_MAP[self._context.current_entry_class]
                    if (
                        self._context.record.remaining_mandatory_addenda
                        + self._context.record.remaining_optional_addenda
                        == 0
                    ):
                        raise ValueError("Addenda found, but no addenda are allowed")

            case RecordTypeCode.ADDENDA:
                self._context.record.remaining_mandatory_addenda = max(
                    0, self._context.record.remaining_mandatory_addenda - 1
                )
                self._context.record.remaining_optional_addenda = max(
                    0, self._context.record.remaining_optional_addenda - 1
                )

            case RecordTypeCode.FILE_CONTROL:
                self._context.file.remaining_padding_records = 10 - (self._context.line_number % 10)

        self._context.current_record_type = record.record_type_code

    def _get_expected_record_type_codes(self) -> set[RecordTypeCode]:
        if self._context.record.remaining_mandatory_addenda > 0:
            return {RecordTypeCode.ADDENDA}
        elif self._context.record.remaining_optional_addenda > 0:
            return {
                RecordTypeCode.ADDENDA,
                RecordTypeCode.ENTRY_DETAIL,
                RecordTypeCode.BATCH_CONTROL,
            }
        else:
            return PARSE_MAP[self._context.current_record_type]
