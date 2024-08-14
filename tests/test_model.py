from datetime import datetime

from nacho.model import FileHeader
from nacho.serializer import RecordSerializer


def test_write_record() -> None:
    original_record = FileHeader(
        immediate_destination="022000021",
        immediate_origin="022000021",
        file_creation_datetime=datetime(2024, 1, 1, 13, 15),
        file_id_modifier="A",
        immediate_destination_name="atest",
        immediate_origin_name="btest"
    )

    serializer = RecordSerializer()

    record_bytes = serializer.write_record(original_record)
    assert record_bytes == b'101 022000021 0220000212401011315A094101                  atest                  btest        '

    read_record = serializer.read_record(record_bytes, FileHeader)
    assert original_record == read_record

    new_record_bytes = serializer.write_record(read_record)
    assert new_record_bytes == record_bytes
