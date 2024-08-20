from dataclasses import dataclass, field

from nacho.model.constant import RecordTypeCode, StandardEntryClassCode
from nacho.processor.parsing.validation import Validation


@dataclass(kw_only=True)
class LineContext:
    line_number: int
    data: bytes


@dataclass(kw_only=True)
class ParseContext:
    line_number: int = 0
    position: tuple[int, int] = (0, 0)

    current_line: bytes | None = None
    current_record_type: RecordTypeCode | None = None
    current_entry_class: StandardEntryClassCode | None = None
    remaining_mandatory_addenda: int = 0
    remaining_optional_addenda: int = 0
    remaining_padding_records: int | None = None

    errors: Validation = field(default_factory=Validation)
