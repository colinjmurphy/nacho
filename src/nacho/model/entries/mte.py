from dataclasses import dataclass
from datetime import date, datetime
from typing import Annotated, Literal

from nacho.model.constant import AddendaTypeCode, RecordTypeCode, TransactionCode
from nacho.model.converter import DatetimeConverter
from nacho.model.field import alphameric_field, numeric_field
from nacho.model.record import BaseAddendaRecord, BaseDetailRecord, Opt, Req


@dataclass(kw_only=True)
class MTEDetailRecord(BaseDetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[TransactionCode, numeric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str | None, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    individual_name: Annotated[str, alphameric_field(40, 54)]
    individual_id_number: Annotated[str, alphameric_field(55, 76)]
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]


@dataclass(kw_only=True)
class MTEAddendaRecord(BaseAddendaRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ADDENDA], numeric_field(1, 1)] = RecordTypeCode.ADDENDA
    addenda_type_code: Annotated[AddendaTypeCode, numeric_field(2, 3)]
    transaction_description: Annotated[str | None, alphameric_field(4, 10, Req)]
    network_id_code: Annotated[str | None, alphameric_field(11, 13, Opt)] = None
    terminal_id_code: Annotated[str | None, alphameric_field(14, 19, Req)]
    terminal_serial_number: Annotated[str | None, alphameric_field(20, 25, Req)]
    transaction_datetime: Annotated[
        date | datetime | None,
        alphameric_field(26, 29, Req, converter=DatetimeConverter("%m%d", "%H%M%S")),
    ]
    terminal_location: Annotated[str | None, alphameric_field(36, 62, Req)]
    terminal_city: Annotated[str | None, alphameric_field(63, 77, Req)]
    terminal_state: Annotated[str | None, alphameric_field(78, 79, Req)]
    trace_number: Annotated[str, alphameric_field(80, 94)]
