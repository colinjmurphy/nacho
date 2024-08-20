from dataclasses import fields
from enum import Enum
from types import UnionType
from typing import Any, Literal, Union, get_args, get_origin

from nacho.model.field import FieldFormat
from nacho.model.record import Record
from nacho.processor.parsing.error import ValidationError

_UNSET = object()


def read_record[T: Record](record: bytes, record_type: type[T]) -> T:
    record_dict = {}

    for field in fields(record_type):
        annotation, field_format = get_args(field.type)

        field_value = record[field_format.position[0] : field_format.position[1]]
        final_value = _UNSET

        try:
            read_value = field_format.converter.read(field_value)

            annotation_types = _get_types(annotation)
            for annotation_type in annotation_types:
                if literal_values := _get_literal_values(annotation_type):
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
        except Exception as e:
            msg = f"Error reading {field.name} for {record_type}: {field_value}"
            raise ValidationError(msg) from e

        if final_value is _UNSET:
            msg = f"Invalid value {read_value} for type {annotation} on field {field.name}"
            raise ValidationError(msg)

        record_dict[field.name] = final_value

    return record_type(**record_dict)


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


def _get_literal_values(annotation: Any) -> tuple[Any, ...] | None:  # noqa: ANN401
    if get_origin(annotation) is Literal:
        return get_args(annotation)
    else:
        return None


def _get_types(annotation: Any) -> tuple[Any, ...]:  # noqa: ANN401
    if get_origin(annotation) in {Union, UnionType}:
        return get_args(annotation)
    else:
        return (annotation,)
