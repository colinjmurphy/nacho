from dataclasses import dataclass
from typing import Annotated, Literal

from nacho.model.constant import RecordTypeCode, ServiceClassCode, TransactionCode
from nacho.model.field import alphameric_field, numeric_field
from nacho.model.record import BaseDetailRecord, BatchControl, Opt, Req


@dataclass(kw_only=True)
class ADVDetailRecord(BaseDetailRecord):
    record_type_code: Annotated[Literal[RecordTypeCode.ENTRY_DETAIL], numeric_field(1, 1)] = RecordTypeCode.ENTRY_DETAIL
    transaction_code: Annotated[TransactionCode, numeric_field(2, 3)]
    receiving_dfi_id: Annotated[str, alphameric_field(4, 12)]
    dfi_account_number: Annotated[str | None, alphameric_field(13, 27, Req)]
    amount: Annotated[int, numeric_field(28, 39)]
    advice_routing_number: Annotated[int, numeric_field(40, 48)]
    file_id: Annotated[str | None, alphameric_field(49, 53, Opt)]
    ach_operator_data: Annotated[str | None, alphameric_field(54, 54, Opt)] = None
    individual_name: Annotated[str, alphameric_field(55, 76, Req)] = None
    discretionary_data: Annotated[str | None, alphameric_field(77, 78, Opt)] = None
    addenda_record_indicator: Annotated[int, numeric_field(79, 79)]
    operator_routing_number: Annotated[int, numeric_field(80, 87)]
    date_of_advice: Annotated[int, numeric_field(88, 90)] = None
    trace_number: Annotated[int, numeric_field(91, 94)]


@dataclass(kw_only=True)
class ADVBatchControl(BatchControl):
    record_type_code: Annotated[
        Literal[RecordTypeCode.BATCH_CONTROL],
        numeric_field(1, 1),
    ] = RecordTypeCode.BATCH_CONTROL
    service_class_code: Annotated[ServiceClassCode, numeric_field(2, 4)]
    entry_count: Annotated[int, numeric_field(5, 10)]
    entry_hash: Annotated[int, numeric_field(11, 20)]
    total_debit_amount: Annotated[int, numeric_field(21, 40)]
    total_credit_amount: Annotated[int, numeric_field(41, 60)]
    company_id: Annotated[str | None, alphameric_field(45, 54, Req)]
    message_authentication_code: Annotated[str | None, alphameric_field(55, 73, Opt)] = None
    originating_dfi_id: Annotated[str, alphameric_field(80, 87)]
    batch_number: Annotated[int, numeric_field(88, 94)]
