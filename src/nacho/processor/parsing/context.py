from dataclasses import dataclass, field

from nacho.model.constant import (
    BLOCKING_FACTOR,
    CREDIT_TRANSACTION_CODES,
    DEBIT_TRANSACTION_CODES,
    SERVICE_CLASS_MAPPING,
    RecordTypeCode,
    ServiceClassCode,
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
from nacho.processor.error.exception import UnexpectedPaddingError, ValidationError
from nacho.processor.error.handler import ErrorHandler, raise_on_error
from nacho.processor.parsing.constant import ADDENDA_COUNT_MAP, PARSE_MAP


@dataclass(kw_only=True)
class FileContext:
    max_batch_number: int = 0
    line_count: int = 0
    remaining_padding_records: int = 0

    batch_count: int = 0
    block_count: int = 0
    entry_count: int = 0
    entry_hash: int = 0
    total_debit: int = 0
    total_credit: int = 0


@dataclass(kw_only=True)
class BatchContext:
    entry_class: StandardEntryClassCode
    service_class: ServiceClassCode
    originating_dfi_id: str
    batch_number: int
    last_trace_number: int = 0

    transaction_codes: set[TransactionCode] = field(default_factory=set)
    entry_count: int = 0
    entry_hash: int = 0
    total_debit: int = 0
    total_credit: int = 0


@dataclass(kw_only=True)
class DetailContext:
    addenda_number: int = 0

    mandatory_addenda: int = 0
    optional_addenda: int = 0


class ParseContext:
    def __init__(self, error_handler: ErrorHandler = raise_on_error) -> None:
        self.error_handler = error_handler

        self.record_type: RecordTypeCode | None = None

        self.file: FileContext | None = None
        self.batch: BatchContext | None = None
        self.detail: DetailContext | None = None

    def update(self, record: Record) -> None:
        expected_type_codes = self._get_expected_record_type_codes()
        if record.record_type_code not in expected_type_codes:
            self.error_handler(ValidationError("Unexpected record type"))

        if record.record_type_code is not RecordTypeCode.ADDENDA:
            if self.detail and self.detail.mandatory_addenda != 0:
                self.error_handler(ValidationError("Missing mandatory addenda"))
            self.detail = None

        match record.record_type_code:
            case RecordTypeCode.FILE_HEADER:
                assert isinstance(record, FileHeader)
                self._update_from_file_header(record)

            case RecordTypeCode.FILE_CONTROL:
                assert isinstance(record, FileControl)
                self._update_from_file_control(record)

            case RecordTypeCode.BATCH_HEADER:
                assert isinstance(record, BatchHeader)
                self._update_from_batch_header(record)

            case RecordTypeCode.BATCH_CONTROL:
                assert isinstance(record, BatchControl)
                self._update_from_batch_control(record)

            case RecordTypeCode.ENTRY_DETAIL:
                assert isinstance(record, BaseDetailRecord)
                self._update_from_detail(record)

            case RecordTypeCode.ADDENDA:
                assert isinstance(record, BaseAddendaRecord)
                self._update_from_addenda(record)

    def update_from_padding(self) -> None:
        self._update_from_block()

        if self.file.remaining_padding_records > 0:
            self.file.remaining_padding_records -= 1
        else:
            self.error_handler(UnexpectedPaddingError())

    def validate(self) -> None:
        if self.file.remaining_padding_records != 0:
            self.error_handler(UnexpectedPaddingError())

    def _update_from_block(self) -> None:
        self.file.line_count += 1

    def _update_from_record(self, record: Record) -> None:
        self._update_from_block()

        self.record_type = record.record_type_code

    def _update_from_file_header(self, file_header: FileHeader) -> None:
        self.file = FileContext()

        self._update_from_record(file_header)

    def _update_from_file_control(self, file_control: FileControl) -> None:
        self._update_from_record(file_control)

        if file_control.batch_count != self.file.batch_count:
            self.error_handler(ValidationError("Invalid batch count"))

        if file_control.entry_count != self.file.entry_count:
            self.error_handler(ValidationError("Invalid entry count"))

        if file_control.entry_hash != self.file.entry_hash:
            self.error_handler(ValidationError("Invalid entry hash"))

        if file_control.total_debit_amount != self.file.total_debit:
            self.error_handler(ValidationError("Invalid total debit amount"))

        if file_control.total_credit_amount != self.file.total_credit:
            self.error_handler(ValidationError("Invalid total credit amount"))

        whole_blocks, remaining_lines = divmod(self.file.line_count, BLOCKING_FACTOR)
        if file_control.block_count != whole_blocks + 1:
            self.error_handler(ValidationError("Invalid block count"))

        self.file.remaining_padding_records = BLOCKING_FACTOR - remaining_lines

    def _update_from_batch_header(self, batch_header: BatchHeader) -> None:
        self._update_from_record(batch_header)

        if batch_header.batch_number <= self.file.max_batch_number:
            self.error_handler(ValidationError("Batch number not ascending"))  # TODO: also check consecutive?

        self.file.batch_count += 1
        self.file.max_batch_number = batch_header.batch_number

        self.batch = BatchContext(
            entry_class=batch_header.standard_entry_class_code,
            service_class=batch_header.service_class_code,
            originating_dfi_id=batch_header.originating_dfi_id,
            batch_number=batch_header.batch_number,
        )

    def _update_from_batch_control(self, batch_control: BatchControl) -> None:
        self._update_from_record(batch_control)

        if batch_control.service_class_code != self.batch.service_class:
            self.error_handler(ValidationError("Mismatched service class codes"))

        if not self.batch.transaction_codes.issubset(SERVICE_CLASS_MAPPING[batch_control.service_class_code]):
            self.error_handler(ValidationError("Invalid transaction codes for service class code"))

        if batch_control.entry_count != self.batch.entry_count:
            self.error_handler(ValidationError("Invalid entry count"))

        if batch_control.entry_hash != self.batch.entry_hash:
            self.error_handler(ValidationError("Invalid entry hash"))

        if batch_control.total_debit_amount != self.batch.total_debit:
            self.error_handler(ValidationError("Invalid total debit amount"))

        if batch_control.total_credit_amount != self.batch.total_credit:
            self.error_handler(ValidationError("Invalid total credit amount"))

        if batch_control.originating_dfi_id != self.batch.originating_dfi_id:
            self.error_handler(ValidationError("Mismatched originating DFI id"))

        if batch_control.batch_number != self.batch.batch_number:
            self.error_handler(ValidationError("Mismatched batch number"))

        self.batch = None

    def _update_from_entry(self, entry: BaseDetailRecord | BaseAddendaRecord) -> None:
        self._update_from_record(entry)

        self.file.entry_count += 1
        self.batch.entry_count += 1

    def _update_from_detail(self, detail: BaseDetailRecord) -> None:
        self._update_from_entry(detail)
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

        if self.batch.last_trace_number and detail.trace_number <= self.batch.last_trace_number:
            self.error_handler(ValidationError("Non-ascending trace number"))
        self.batch.last_trace_number = detail.trace_number

        if detail.addenda_record_indicator:
            (self.detail.mandatory_addenda, self.detail.optional_addenda) = ADDENDA_COUNT_MAP[self.batch.entry_class]

            if self.detail.mandatory_addenda + self.detail.optional_addenda == 0:
                self.error_handler(ValidationError("Addenda found, but no addenda are allowed"))

    def _update_from_addenda(self, addenda: BaseAddendaRecord) -> None:
        self._update_from_entry(addenda)

        self.detail.mandatory_addenda = max(0, self.detail.mandatory_addenda - 1)
        self.detail.optional_addenda = max(0, self.detail.optional_addenda - 1)

    def _get_expected_record_type_codes(self) -> set[RecordTypeCode]:
        if self.detail and self.detail.mandatory_addenda > 0:
            return {RecordTypeCode.ADDENDA}
        elif self.detail and self.detail.optional_addenda > 0:
            return {
                RecordTypeCode.ADDENDA,
                RecordTypeCode.ENTRY_DETAIL,
                RecordTypeCode.BATCH_CONTROL,
            }
        else:
            return PARSE_MAP[self.record_type]
