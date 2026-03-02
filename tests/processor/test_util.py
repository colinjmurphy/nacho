from datetime import date, datetime

from nacho.model.constant import ServiceClassCode, StandardEntryClassCode
from nacho.model.record import BatchHeader, FileHeader
from nacho.processor.parsing.util import parse_record
from nacho.processor.util import write_record


def test_write_file_header() -> None:
    original_record = FileHeader(
        immediate_destination="022000021",
        immediate_origin="022000021",
        file_creation_datetime=datetime(2024, 1, 1, 13, 15),
        file_id_modifier="A",
        immediate_destination_name="atest",
        immediate_origin_name="btest",
    )

    record_bytes = write_record(original_record)
    assert (
        record_bytes
        == b"101022000021 022000021 2401011315A094101atest                  btest                          "
    )

    record_dataclass = parse_record(record_bytes, FileHeader)
    assert original_record == record_dataclass

    new_record_bytes = write_record(record_dataclass)
    assert new_record_bytes == record_bytes


def test_write_batch_header() -> None:
    original_record = BatchHeader(
        service_class_code=ServiceClassCode.CREDITS_ONLY,
        company_name="name",
        company_id="id",
        standard_entry_class_code=StandardEntryClassCode.PPD,
        company_entry_description="desc",
        effective_entry_date=date(2024, 1, 1),
        originator_status_code="A",
        originating_dfi_id="1234",
        batch_number=1,
    )

    record_bytes = write_record(original_record)
    assert (
        record_bytes
        == b"5220name                                id        PPDdesc            240101   A1234    0000001"
    )

    record_dataclass = parse_record(record_bytes, BatchHeader)
    assert original_record == record_dataclass

    new_record_bytes = write_record(record_dataclass)
    assert new_record_bytes == record_bytes
