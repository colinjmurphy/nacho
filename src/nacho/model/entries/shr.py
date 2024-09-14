from dataclasses import dataclass
from datetime import date
from typing import Annotated, Literal

from nacho.model.constant import AddendaTypeCode, RecordTypeCode, TransactionCode
from nacho.model.converter import DatetimeConverter
from nacho.model.field import alphameric_field, numeric_field
from nacho.model.record import BaseAddendaRecord, BaseDetailRecord, Opt, Req


@dataclass(kw_only=True)
class SHRDetailRecord(BaseDetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[TransactionCode, numeric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str | None, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    card_expiration_date: Annotated[date | None, alphameric_field(40, 43, Req, converter=DatetimeConverter("%m%y"))]
    document_reference_number: Annotated[str | None, alphameric_field(44, 54, Req)]
    individual_card_account_number: Annotated[str | None, alphameric_field(55, 76, Req)]
    card_transaction_type_code: Annotated[str, alphameric_field(77, 78)]
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class SHRAddendaRecord(BaseAddendaRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ADDENDA], numeric_field(1, 1)] = RecordTypeCode.ADDENDA
    addenda_type_code: Annotated[AddendaTypeCode, numeric_field(2, 3)]
    reference_information_1: Annotated[str | None, alphameric_field(4, 10, Opt)] = None
    reference_information_2: Annotated[str | None, alphameric_field(11, 13, Opt)] = None
    terminal_id_code: Annotated[str | None, alphameric_field(14, 19, Req)]
    transaction_serial_number: Annotated[str | None, alphameric_field(20, 25, Req)]
    transaction_date: Annotated[date | None, alphameric_field(26, 29, Req, converter=DatetimeConverter("%m%d"))]
    auth_code_or_expiration_date: Annotated[str | None, alphameric_field(30, 35, Opt)] = None
    terminal_location: Annotated[str | None, alphameric_field(36, 62, Req)]
    terminal_city: Annotated[str | None, alphameric_field(63, 77, Req)]
    terminal_state: Annotated[str | None, alphameric_field(78, 79, Req)]
    trace_number: Annotated[int, numeric_field(80, 94)]
