from dataclasses import dataclass
from enum import IntEnum, StrEnum

from nacho.model.converter import Converter, IntConverter, StrConverter

_STR_CONVERTER = StrConverter()
_INT_CONVERTER = IntConverter()


class FieldInclusion(StrEnum):
    MANDATORY = "M"
    REQUIRED = "R"
    OPTIONAL = "O"
    OPERATOR = "ACH"


Req = FieldInclusion.REQUIRED
Opt = FieldInclusion.OPTIONAL
Ach = FieldInclusion.OPERATOR


class FieldFormat(IntEnum):
    ALPHAMERIC = 0
    NUMERIC = 1


@dataclass
class Field:
    format: FieldFormat
    position: tuple[int, int]
    inclusion: FieldInclusion
    converter: Converter


def alphameric_field(
    start: int,
    end: int,
    inclusion: FieldInclusion = FieldInclusion.MANDATORY,
    converter: Converter = _STR_CONVERTER,
) -> Field:
    return Field(FieldFormat.ALPHAMERIC, (start - 1, end), inclusion, converter)


def numeric_field(
    start: int,
    end: int,
    inclusion: FieldInclusion = FieldInclusion.MANDATORY,
    converter: Converter = _INT_CONVERTER,
) -> Field:
    return Field(FieldFormat.NUMERIC, (start - 1, end), inclusion, converter)
