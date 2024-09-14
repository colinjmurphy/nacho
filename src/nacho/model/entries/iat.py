from dataclasses import dataclass
from datetime import date
from typing import Annotated, Literal

from nacho.model.constant import (
    RecordTypeCode,
    ServiceClassCode,
    StandardEntryClassCode,
    TransactionCode,
)
from nacho.model.converter import DatetimeConverter
from nacho.model.field import Ach, Opt, Req, alphameric_field, numeric_field
from nacho.model.record import BaseDetailRecord, BatchHeader


@dataclass(kw_only=True)
class IATBatchHeader(BatchHeader):
    record_type_code: Annotated[Literal[RecordTypeCode.BATCH_HEADER], numeric_field(1, 1)] = RecordTypeCode.BATCH_HEADER
    service_class_code: Annotated[ServiceClassCode, numeric_field(2, 4)]
    iat_indicator: Annotated[str | None, alphameric_field(5, 20, Opt)] = None
    foreign_exchange_indicator: Annotated[str, alphameric_field(21, 22)]
    foreign_exchange_reference_indicator: Annotated[str | None, alphameric_field(23, 23, Req)]
    foreign_exchange_reference: Annotated[str | None, alphameric_field(24, 38, Req)]
    iso_destination_country_code: Annotated[str, alphameric_field(39, 40)]
    originator_id: Annotated[str, alphameric_field(41, 50)]
    standard_entry_class_code: Annotated[StandardEntryClassCode, alphameric_field(51, 53)]
    company_entry_description: Annotated[str, alphameric_field(54, 63)]
    iso_originating_currency_code: Annotated[str | None, alphameric_field(64, 66)] = None
    iso_destination_currency_code: Annotated[str | None, alphameric_field(67, 69)] = None
    effective_entry_date: Annotated[date | None, alphameric_field(70, 75, Req, converter=DatetimeConverter("%y%m%d"))]
    settlement_date: Annotated[date | None, alphameric_field(76, 78, Ach, converter=DatetimeConverter("%j"))] = None
    originator_status_code: Annotated[str, alphameric_field(79, 79)]
    originating_dfi_identification: Annotated[str, alphameric_field(80, 87)]
    batch_number: Annotated[int, numeric_field(88, 94)]


@dataclass(kw_only=True)
class IATDetailRecord(BaseDetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[TransactionCode, numeric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    number_of_addenda_records: Annotated[int, numeric_field(13, 16)]
    amount: Annotated[int, numeric_field(30, 39)]
    dfi_account_number: Annotated[str, alphameric_field(40, 74)]
    ofac_screening_indicator: Annotated[str | None, alphameric_field(77, 77, Opt)] = None
    secondary_ofac_screening_indicator: Annotated[str | None, alphameric_field(78, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]
