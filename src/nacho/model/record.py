from dataclasses import dataclass
from datetime import date, datetime
from typing import Annotated, Literal, Self

from nacho.model.constant import (
    BLOCKING_FACTOR,
    FORMAT_CODE,
    RECORD_SIZE,
    AddendaTypeCode,
    RecordTypeCode,
    ServiceClassCode,
    StandardEntryClassCode,
)
from nacho.model.converter import DatetimeConverter
from nacho.model.field import FieldInclusion, alphameric_field, numeric_field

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
    file_creation_datetime: Annotated[
        date | datetime,
        alphameric_field(24, 33, converter=DatetimeConverter("%y%m%d%H%M")),
    ]
    file_id_modifier: Annotated[str, alphameric_field(34, 34)]
    record_size: Annotated[Literal[94], numeric_field(35, 37)] = RECORD_SIZE
    blocking_factor: Annotated[Literal[10], numeric_field(38, 39)] = BLOCKING_FACTOR
    format_code: Annotated[Literal[1], numeric_field(40, 40)] = FORMAT_CODE
    immediate_destination_name: Annotated[str | None, alphameric_field(41, 63, Opt)] = None
    immediate_origin_name: Annotated[str | None, alphameric_field(64, 86, Opt)] = None
    reference_code: Annotated[str | None, alphameric_field(87, 94, Opt)] = None


@dataclass(kw_only=True)
class FileControl(Record):
    record_type_code: Annotated[Literal[RecordTypeCode.FILE_CONTROL], numeric_field(1, 1)] = RecordTypeCode.FILE_CONTROL
    batch_count: Annotated[int, numeric_field(2, 7)]
    block_count: Annotated[int, numeric_field(8, 13)]
    entry_count: Annotated[int, numeric_field(14, 21)]
    entry_hash: Annotated[int, numeric_field(22, 31)]
    total_debit_amount: Annotated[int, numeric_field(32, 43)]
    total_credit_amount: Annotated[int, numeric_field(44, 55)]


@dataclass(kw_only=True)
class BatchHeader(Record):
    record_type_code: Annotated[Literal[RecordTypeCode.BATCH_HEADER], numeric_field(1, 1)] = RecordTypeCode.BATCH_HEADER
    service_class_code: Annotated[ServiceClassCode, numeric_field(2, 4)]
    company_name: Annotated[str, alphameric_field(5, 20)]
    company_discretionary_data: Annotated[str | None, alphameric_field(21, 40, Opt)] = None
    company_identification: Annotated[str, alphameric_field(41, 50)]
    standard_entry_class_code: Annotated[StandardEntryClassCode, alphameric_field(51, 53)]
    company_entry_description: Annotated[str, alphameric_field(54, 63)]
    company_descriptive_date: Annotated[str | None, alphameric_field(64, 69, Opt)] = None
    effective_entry_date: Annotated[date, alphameric_field(70, 75, Req, converter=DatetimeConverter("%y%m%d"))]
    settlement_date: Annotated[date | None, alphameric_field(76, 78, Ach, converter=DatetimeConverter("%j"))] = None
    originator_status_code: Annotated[str, alphameric_field(79, 79)]
    originating_dfi_identification: Annotated[str, alphameric_field(80, 87)]
    batch_number: Annotated[int, numeric_field(88, 94)]


@dataclass(kw_only=True)
class BatchControl(Record):
    record_type_code: Annotated[
        Literal[RecordTypeCode.BATCH_CONTROL],
        numeric_field(1, 1),
    ] = RecordTypeCode.BATCH_CONTROL
    service_class_code: Annotated[ServiceClassCode, numeric_field(2, 4)]
    entry_count: Annotated[int, numeric_field(5, 10)]
    entry_hash: Annotated[int, numeric_field(11, 20)]
    total_debit_amount: Annotated[int, numeric_field(21, 32)]
    total_credit_amount: Annotated[int, numeric_field(33, 44)]
    company_identification: Annotated[str, alphameric_field(45, 54, Req)]
    message_authentication_code: Annotated[str | None, alphameric_field(55, 73, Opt)] = None
    originating_dfi_id: Annotated[str, alphameric_field(80, 87)]
    batch_number: Annotated[int, numeric_field(88, 94)]


@dataclass(kw_only=True)
class DetailRecord(Record):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class ARCDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    check_serial_number: Annotated[str, alphameric_field(40, 54)]
    individual_or_company_name: Annotated[str | None, alphameric_field(55, 76, Opt)] = None
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class BOCDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    check_serial_number: Annotated[str, alphameric_field(40, 54)]
    individual_or_company_name: Annotated[str | None, alphameric_field(55, 76, Opt)] = None
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class CCDDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    id_number: Annotated[str | None, alphameric_field(40, 54, Opt)] = None
    receiving_company_name: Annotated[str, alphameric_field(55, 76, Req)]
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class CIEDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    individual_name: Annotated[str, alphameric_field(40, 54, Req)]
    individual_id_number: Annotated[str, alphameric_field(55, 76)]
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class CTXDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    id_number: Annotated[str | None, alphameric_field(40, 54, Opt)] = None
    addenda_records_count: Annotated[int, numeric_field(55, 58)]
    receiving_company_name_or_id_number: Annotated[str, alphameric_field(59, 74, Req)]
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class PPDDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    individual_id_number: Annotated[str | None, alphameric_field(40, 54, Opt)] = None
    individual_name: Annotated[str, alphameric_field(55, 76, Req)]
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class TELDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    individual_id_number: Annotated[str | None, alphameric_field(40, 54, Opt)] = None
    individual_name: Annotated[str, alphameric_field(55, 76)]
    payment_type_code: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class WEBDetailRecord(DetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[str, alphameric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    individual_id_number: Annotated[str | None, alphameric_field(40, 54, Opt)] = None  # TODO: sometimes required
    individual_name: Annotated[str, alphameric_field(55, 76)]
    payment_type_code: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class AddendaRecord(Record):
    record_type_code: Annotated[Literal[RecordTypeCode.ADDENDA], numeric_field(1, 1)] = RecordTypeCode.ADDENDA
    addenda_type_code: Annotated[AddendaTypeCode, numeric_field(2, 3)]


@dataclass(kw_only=True)
class GeneralAddendaRecord(AddendaRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ADDENDA], numeric_field(1, 1)] = RecordTypeCode.ADDENDA
    addenda_type_code: Annotated[
        Literal[AddendaTypeCode.ADDENDA_RECORD],
        numeric_field(2, 3),
    ] = AddendaTypeCode.ADDENDA_RECORD
    payment_related_information: Annotated[str | None, alphameric_field(4, 83, Opt)] = None
    addenda_sequence_number: Annotated[int, numeric_field(84, 87)]
    entry_detail_sequence_number: Annotated[int, numeric_field(88, 94)]
