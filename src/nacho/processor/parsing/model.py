from dataclasses import dataclass, field

from nacho.model.constant import (
    CREDIT_TRANSACTION_CODES,
    DEBIT_TRANSACTION_CODES,
    SERVICE_CLASS_MAPPING,
    RecordTypeCode,
    StandardEntryClassCode,
    TransactionCode,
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
from nacho.processor.parsing.constant import ADDENDA_COUNT_MAP


@dataclass(kw_only=True)
class FileContext:
    batch_count: int = 0
    block_count: int = 0
    entry_count: int = 0
    entry_hash: int = 0
    total_debit: int = 0
    total_credit: int = 0
    remaining_padding_records: int | None = None


@dataclass(kw_only=True)
class BatchContext:
    entry_class: StandardEntryClassCode

    transaction_codes: set[TransactionCode] = field(default_factory=set)
    entry_count: int = 0
    entry_hash: int = 0
    total_debit: int = 0
    total_credit: int = 0


@dataclass(kw_only=True)
class DetailContext:
    mandatory_addenda: int = 0
    optional_addenda: int = 0


class ParseContext:
    def __init__(self) -> None:
        self.record_type: RecordTypeCode | None = None

        self.file = FileContext()
        self.batch: BatchContext | None = None
        self.detail: DetailContext | None = None

    def update_from_block(self) -> None:
        self.file.block_count += 1

    def update_from_record(self, record: Record) -> None:
        self.update_from_block()

        self.record_type = record.record_type_code

    def update_from_file_header(self, file_header: FileHeader) -> None:
        self.update_from_record(file_header)

    def update_from_file_control(self, file_control: FileControl) -> None:
        self.update_from_record(file_control)

    def update_from_batch_header(self, batch_header: BatchHeader) -> None:
        self.update_from_record(batch_header)

        self.batch = BatchContext(entry_class=batch_header.standard_entry_class_code)

    def validate_batch_control(self, batch_control: BatchControl) -> None:
        self.update_from_record(batch_control)

        if not self.batch.transaction_codes.issubset(SERVICE_CLASS_MAPPING[batch_control.service_class_code]):
            raise ValueError("Invalid transaction codes for service class code")

        if batch_control.entry_count != self.batch.entry_count:
            raise ValueError("Invalid entry count")

        if batch_control.entry_hash != self.batch.entry_hash:
            raise ValueError("Invalid entry hash")

        if batch_control.total_debit_amount != self.batch.total_debit:
            raise ValueError("Invalid total debit amount")

        if batch_control.total_credit_amount != self.batch.total_credit:
            raise ValueError("Invalid total credit amount")

        self.detail = None
        self.batch = None

    def update_from_entry(self, entry: BaseDetailRecord | BaseAddendaRecord) -> None:
        self.update_from_record(entry)

        self.file.entry_count += 1
        self.batch.entry_count += 1

    def update_from_detail(self, detail: BaseDetailRecord) -> None:
        self.update_from_entry(detail)
        self.detail = DetailContext()

        self.file.entry_hash += int(detail.receiving_dfi_id[:8])
        self.file.entry_hash %= 1_00000_00000
        self.batch.entry_hash += int(detail.receiving_dfi_id[:8])
        self.batch.entry_hash %= 1_00000_00000

        self.batch.transaction_codes.add(detail.transaction_code)

        if detail.transaction_code in DEBIT_TRANSACTION_CODES:
            self.file.total_debit += detail.amount
            self.batch.total_debit += detail.amount
        elif detail.transaction_code in CREDIT_TRANSACTION_CODES:
            self.file.total_credit += detail.amount
            self.batch.total_credit += detail.amount

        if detail.addenda_record_indicator:
            (self.detail.mandatory_addenda, self.detail.optional_addenda) = ADDENDA_COUNT_MAP[self.batch.entry_class]

    def update_from_addenda(self, addenda: BaseAddendaRecord) -> None:
        self.update_from_entry(addenda)

        self.detail.mandatory_addenda = max(0, self.detail.mandatory_addenda - 1)
        self.detail.optional_addenda = max(0, self.detail.optional_addenda - 1)
