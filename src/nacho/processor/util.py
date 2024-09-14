from dataclasses import fields
from typing import get_args

from nacho.model.field import FieldFormat
from nacho.model.record import Record


def write_record(record: Record) -> bytes:
    record_array = bytearray(b" " * 94)

    for field in fields(record):
        field_type, field_format = get_args(field.type)
        field_value = getattr(record, field.name)
        field_width = field_format.position[1] - field_format.position[0]

        match field_format.format:
            case FieldFormat.NUMERIC:
                value = field_format.converter.write(field_value).zfill(field_width)
            case FieldFormat.ALPHAMERIC:
                value = field_format.converter.write(field_value).ljust(field_width)
            case _:
                raise ValueError("Invalid format")

        assert len(value) == field_width
        record_array[field_format.position[0] : field_format.position[1]] = value

    return bytes(record_array)
