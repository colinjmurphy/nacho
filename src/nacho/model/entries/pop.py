from dataclasses import dataclass
from typing import Annotated, Literal

from nacho.model.constant import RecordTypeCode, TransactionCode
from nacho.model.field import alphameric_field, numeric_field
from nacho.model.record import BaseDetailRecord, Opt, Req


@dataclass(kw_only=True)
class POPDetailRecord(BaseDetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[TransactionCode, numeric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str | None, alphameric_field(13, 29, Req)]
    amount: Annotated[int, numeric_field(30, 39)]
    check_serial_number: Annotated[str, alphameric_field(40, 48)]
    terminal_city: Annotated[str, alphameric_field(49, 52)]
    terminal_state: Annotated[str, alphameric_field(53, 54)]
    individual_or_company_name: Annotated[str | None, alphameric_field(55, 76, Opt)] = None
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    trace_number: Annotated[int, numeric_field(80, 94)]
