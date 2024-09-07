from dataclasses import dataclass, field

from nacho.model.constant import RecordTypeCode, StandardEntryClassCode
from nacho.processor.parsing.validation import Validation


@dataclass(kw_only=True)
class FileContext:
    remaining_padding_records: int | None = None


@dataclass(kw_only=True)
class BatchContext:
    pass


@dataclass(kw_only=True)
class RecordContext:
    remaining_mandatory_addenda: int = 0
    remaining_optional_addenda: int = 0


@dataclass(kw_only=True)
class ParseContext:
    line_data: bytes | None = None
    line_number: int = 0
    line_position: tuple[int, int] = (0, 0)

    current_record_type: RecordTypeCode | None = None
    current_entry_class: StandardEntryClassCode | None = None

    file: FileContext = field(default_factory=FileContext)
    batch: BatchContext = field(default_factory=BatchContext)
    record: RecordContext = field(default_factory=RecordContext)

    errors: Validation = field(default_factory=Validation)
