from dataclasses import dataclass
from datetime import date, datetime
from typing import Annotated, Literal, Self

from nacho.constant import BLOCKING_FACTOR, FORMAT_CODE, RECORD_SIZE, RecordTypeCode, ServiceClassCode, StandardEntryClassCode
from nacho.converter import DatetimeConverter
from nacho.field import alphameric_field, FieldInclusion, numeric_field

Req = FieldInclusion.REQUIRED
Opt = FieldInclusion.OPTIONAL
Ach = FieldInclusion.OPERATOR


@dataclass(kw_only=True)
class Record:
    record_type_code: RecordTypeCode

    @classmethod
    def from_line(cls, line: bytes) -> Self:
        pass


@dataclass(kw_only=True)
class FileHeader(Record):
    record_type_code: Annotated[Literal[RecordTypeCode.FILE_HEADER], numeric_field(1, 1)] = RecordTypeCode.FILE_HEADER
    priority_code: Annotated[Literal[1], numeric_field(2, 3, Req)] = 1
    immediate_destination: Annotated[str, alphameric_field(4, 13)]
    immediate_origin: Annotated[str, alphameric_field(14, 23)]
    file_creation_datetime: Annotated[date | datetime, alphameric_field(24, 33, converter=DatetimeConverter("%y%m%d%H%M"))]
    file_id_modifier: Annotated[str, alphameric_field(34, 34)]
    record_size: Annotated[Literal[94], numeric_field(35, 37)] = RECORD_SIZE
    blocking_factor: Annotated[Literal[10], numeric_field(38, 39)] = BLOCKING_FACTOR
    format_code: Annotated[Literal[1], numeric_field(40, 40)] = FORMAT_CODE
    immediate_destination_name: Annotated[str | None, alphameric_field(41, 63, Opt)] = None
    immediate_origin_name: Annotated[str | None, alphameric_field(64, 86, Opt)] = None
    reference_code: Annotated[str | None, alphameric_field(87, 94, Opt)] = None


class FileControl(Record):
    record_type_code: Annotated[Literal[RecordTypeCode.FILE_CONTROL], numeric_field(1, 1)] = RecordTypeCode.FILE_CONTROL
    batch_count: Annotated[int, numeric_field(2, 7)]
    block_count: Annotated[int, numeric_field(8, 13)]
    entry_count: Annotated[int, numeric_field(14, 21)]
    entry_hash: Annotated[int, numeric_field(22, 31)]
    total_debit_amount: Annotated[int, numeric_field(32, 43)]
    total_credit_amount: Annotated[int, numeric_field(44, 55)]


class BatchHeader(Record):
    record_type_code: Annotated[Literal[RecordTypeCode.BATCH_HEADER], numeric_field(1, 1)] = RecordTypeCode.BATCH_HEADER
    service_class_code: Annotated[ServiceClassCode, numeric_field(2, 4)]
    company_name: Annotated[str, alphameric_field(5, 20)]
    company_discretionary_data: Annotated[str | None, alphameric_field(21, 40, Opt)] = None
    company_identification: Annotated[str, alphameric_field(41, 50)]
    standard_entry_class_code: Annotated[StandardEntryClassCode, alphameric_field(51, 53)]
    company_entry_description: Annotated[str, alphameric_field(54, 63)]
    company_descriptive_date: Annotated[str | None, alphameric_field(64, 69, Opt)] = None
    effective_entry_date: Annotated[date, alphameric_field(70, 75, Req)]
    settlement_date: Annotated[date | None, alphameric_field(76, 78, Ach, converter=DatetimeConverter("%j"))] = None
    originator_status_code: Annotated[str, alphameric_field(79, 79)]
    originating_dfi_identification: Annotated[str, alphameric_field(80, 87)]
    batch_number: Annotated[int, numeric_field(88, 94)]


class BatchControl(Record):
    record_type_code: Literal[RecordTypeCode.BATCH_CONTROL] = RecordTypeCode.BATCH_CONTROL
    service_class_code: ServiceClassCode
    entry_count: int
    entry_hash: int
    total_debit_amount: int
    total_credit_amount: int
    company_identification: str
    message_authentication_code: str
    originating_dfi_identification: str
    batch_number: int


class DetailRecord(Record):
    record_type_code: Literal[RecordTypeCode.ENTRY_DETAIL] = RecordTypeCode.ENTRY_DETAIL


class ARCDetailRecord(DetailRecord):
    record_type_code: Literal[RecordTypeCode.ENTRY_DETAIL] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: int
    receiving_dfi_id: str
    dfi_account_number: str
    amount: int
    check_serial_number: str
    individual_or_company_name: str | None = None
    discretionary_data: str | None = None
    addenda_record_indicator: int
    trace_number: int


class BOCDetailRecord(DetailRecord):
    record_type_code: Literal[RecordTypeCode.ENTRY_DETAIL] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: int
    receiving_dfi_id: str
    dfi_account_number: str
    amount: int
    check_serial_number: str
    individual_or_company_name: str | None = None
    discretionary_data: str | None = None
    addenda_record_indicator: int
    trace_number: int


class CCDDetailRecord(DetailRecord):
    record_type_code: Literal[RecordTypeCode.ENTRY_DETAIL] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: int
    receiving_dfi_id: str
    dfi_account_number: str
    amount: int
    id_number: str
    company_name: str | None = None
    discretionary_data: str | None = None
    addenda_record_indicator: int
    trace_number: int


class CIEDetailRecord(DetailRecord):
    record_type_code: Literal[RecordTypeCode.ENTRY_DETAIL] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: int
    receiving_dfi_id: str
    dfi_account_number: str
    amount: int
    individual_name: str
    individual_id_number: str | None = None
    discretionary_data: str | None = None
    addenda_record_indicator: int
    trace_number: int


class CTXDetailRecord(DetailRecord):
    record_type_code: Literal[RecordTypeCode.ENTRY_DETAIL] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: int
    receiving_dfi_id: str
    dfi_account_number: str
    amount: int
    id_number: str
    addenda_records_count: str | None = None
    receiving_company_name_or_id_number: str | None = None
    discretionary_data: int
    addenda_record_indicator: int
    trace_number: int


class PPDDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    individual_id_number: Annotated[str, alphameric_field(40, 54, Opt)]
    individual_name: Annotated[str, alphameric_field(55, 76, Req)]
    discretionary_data: Annotated[str, alphameric_field(77, 78, Opt)]
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]
