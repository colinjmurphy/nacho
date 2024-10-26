from dataclasses import fields
from enum import Enum
from types import UnionType
from typing import Any, Literal, Union, get_args, get_origin

from nacho.model.constant import (
    RecordTypeCode,
    StandardEntryClassCode,
)
from nacho.model.record import (
    BatchHeader,
    Record,
)
from nacho.processor.error.exception import InvalidFieldValueError, UnreadableFieldValueError
from nacho.processor.error.handler import ErrorHandler, raise_on_error
from nacho.processor.parsing.constant import (
    ADDENDA_CLASS_MAP,
    BATCH_CLASS_MAP,
    DETAIL_CLASS_MAP,
    RECORD_CLASS_MAP,
)

_UNSET = object()


def get_record_class(record_type_code: RecordTypeCode, entry_class: StandardEntryClassCode) -> type[Record]:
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


def parse_record[T: Record](
    record_bytes: bytes, record_type: type[T], error_handler: ErrorHandler = raise_on_error
) -> T:
    record_dict = {}

    for field in fields(record_type):
        annotation, field_format = get_args(field.type)

        field_value = record_bytes[field_format.position[0] : field_format.position[1]]
        final_value = _UNSET

        try:
            read_value = field_format.converter.read(field_value)
        except Exception:
            error_handler(UnreadableFieldValueError(field.name, field_value, field_format.position))
            read_value = None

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
            error_handler(InvalidFieldValueError(field.name, read_value, field_format.position))
            final_value = None

        record_dict[field.name] = final_value

    return record_type(**record_dict)


def get_literal_values(annotation: Any) -> tuple[Any, ...] | None:  # noqa: ANN401
    if get_origin(annotation) is Literal:
        return get_args(annotation)
    else:
        return None


def get_types(annotation: Any) -> tuple[Any, ...]:  # noqa: ANN401
    if get_origin(annotation) in {Union, UnionType}:
        return get_args(annotation)
    else:
        return (annotation,)
