from dataclasses import fields
from enum import Enum
from typing import Any, get_args, get_origin, Literal

from nacho.field import FieldFormat
from nacho.model import Record


class RecordSerializer:
    def read_record(self, record: bytes, record_type: type[Record]) -> Record:
        record_dict = {}

        for field in fields(record_type):
            field_type, field_format = get_args(field.type)
            field_value = record[field_format.position[0]:field_format.position[1]]

            value = field_format.converter.read(field_value)

            type_ = _unpack(field_type)
            if isinstance(type_, Enum):
                value = type(type_)(value)

            record_dict[field.name] = value

        return record_type(**record_dict)

    def write_record(self, record: Record) -> bytes:
        record_array = bytearray(b" " * 94)

        for field in fields(record):
            field_type, field_format = get_args(field.type)
            field_value = getattr(record, field.name)
            field_width = field_format.position[1] - field_format.position[0]

            match field_format.format:
                case FieldFormat.NUMERIC:
                    value = field_format.converter.write(field_value).zfill(field_width)
                case FieldFormat.ALPHAMERIC:
                    value = field_format.converter.write(field_value).rjust(field_width)
                case _:
                    raise ValueError("Invalid format")

            assert len(value) == field_width
            record_array[field_format.position[0]:field_format.position[1]] = value

        return bytes(record_array)


def _unpack(annotation: Any) -> Any:
    if get_origin(annotation) is Literal:
        return get_args(annotation)[0]

    return annotation
