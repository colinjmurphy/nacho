from nacho.model.constant import RecordTypeCode, StandardEntryClassCode
from nacho.model.entries.ack import ACKAddendaRecord
from nacho.model.entries.arc import ARCDetailRecord
from nacho.model.entries.atx import ATXAddendaRecord, ATXDetailRecord
from nacho.model.entries.boc import BOCDetailRecord
from nacho.model.entries.ccd import CCDAddendaRecord, CCDDetailRecord
from nacho.model.entries.cie import CIEAddendaRecord, CIEDetailRecord
from nacho.model.entries.ctx import CTXAddendaRecord, CTXDetailRecord
from nacho.model.entries.dne import DNEAddendaRecord, DNEDetailRecord
from nacho.model.entries.enr import ENRAddendaRecord, ENRDetailRecord
from nacho.model.entries.mte import MTEAddendaRecord, MTEDetailRecord
from nacho.model.entries.pop import POPDetailRecord
from nacho.model.entries.pos import POSAddendaRecord, POSDetailRecord
from nacho.model.entries.ppd import PPDAddendaRecord, PPDDetailRecord
from nacho.model.entries.rck import RCKDetailRecord
from nacho.model.entries.shr import SHRAddendaRecord, SHRDetailRecord
from nacho.model.entries.tel import TELDetailRecord
from nacho.model.entries.trc import TRCDetailRecord
from nacho.model.entries.trx import TRXAddendaRecord, TRXDetailRecord
from nacho.model.entries.web import WEBAddendaRecord, WEBDetailRecord
from nacho.model.entries.xck import XCKDetailRecord
from nacho.model.record import (
    BatchControl,
    BatchHeader,
    DetailRecord,
    FileControl,
    FileHeader,
    Record,
)
from nacho.processor.validation import ValidationError

_PARSE_MAP: dict[RecordTypeCode | None, set[RecordTypeCode]] = {
    None: {RecordTypeCode.FILE_HEADER},
    RecordTypeCode.FILE_HEADER: {
        RecordTypeCode.BATCH_HEADER,
        RecordTypeCode.FILE_CONTROL,
    },
    RecordTypeCode.BATCH_HEADER: {
        RecordTypeCode.ENTRY_DETAIL,
        RecordTypeCode.BATCH_CONTROL,
    },
    RecordTypeCode.ENTRY_DETAIL: {
        RecordTypeCode.ENTRY_DETAIL,
        RecordTypeCode.BATCH_CONTROL,
    },
    RecordTypeCode.ADDENDA: {
        RecordTypeCode.ENTRY_DETAIL,
        RecordTypeCode.BATCH_CONTROL,
    },
    RecordTypeCode.BATCH_CONTROL: {
        RecordTypeCode.BATCH_HEADER,
        RecordTypeCode.FILE_CONTROL,
    },
    RecordTypeCode.FILE_CONTROL: set(),
}

_RECORD_CLASS_MAP = {
    RecordTypeCode.FILE_HEADER: FileHeader,
    RecordTypeCode.BATCH_HEADER: BatchHeader,
    RecordTypeCode.BATCH_CONTROL: BatchControl,
    RecordTypeCode.FILE_CONTROL: FileControl,
}

_ENTRY_CLASS_MAP = {
    StandardEntryClassCode.ARC: ARCDetailRecord,
    StandardEntryClassCode.ATX: ATXDetailRecord,
    StandardEntryClassCode.BOC: BOCDetailRecord,
    StandardEntryClassCode.CCD: CCDDetailRecord,
    StandardEntryClassCode.CIE: CIEDetailRecord,
    StandardEntryClassCode.CTX: CTXDetailRecord,
    StandardEntryClassCode.DNE: DNEDetailRecord,
    StandardEntryClassCode.ENR: ENRDetailRecord,
    StandardEntryClassCode.MTE: MTEDetailRecord,
    StandardEntryClassCode.POP: POPDetailRecord,
    StandardEntryClassCode.POS: POSDetailRecord,
    StandardEntryClassCode.PPD: PPDDetailRecord,
    StandardEntryClassCode.RCK: RCKDetailRecord,
    StandardEntryClassCode.SHR: SHRDetailRecord,
    StandardEntryClassCode.TEL: TELDetailRecord,
    StandardEntryClassCode.TRC: TRCDetailRecord,
    StandardEntryClassCode.TRX: TRXDetailRecord,
    StandardEntryClassCode.WEB: WEBDetailRecord,
    StandardEntryClassCode.XCK: XCKDetailRecord,
}

_ADDENDA_CLASS_MAP = {
    StandardEntryClassCode.ACK: ACKAddendaRecord,
    StandardEntryClassCode.ATX: ATXAddendaRecord,
    StandardEntryClassCode.CCD: CCDAddendaRecord,
    StandardEntryClassCode.CIE: CIEAddendaRecord,
    StandardEntryClassCode.CTX: CTXAddendaRecord,
    StandardEntryClassCode.DNE: DNEAddendaRecord,
    StandardEntryClassCode.ENR: ENRAddendaRecord,
    StandardEntryClassCode.MTE: MTEAddendaRecord,
    StandardEntryClassCode.POS: POSAddendaRecord,
    StandardEntryClassCode.PPD: PPDAddendaRecord,
    StandardEntryClassCode.SHR: SHRAddendaRecord,
    StandardEntryClassCode.TRX: TRXAddendaRecord,
    StandardEntryClassCode.WEB: WEBAddendaRecord,
}

_ADDENDA_COUNT_MAP = {
    StandardEntryClassCode.ACK: (0, 1),
    StandardEntryClassCode.ADV: (0, 0),
    StandardEntryClassCode.ARC: (0, 0),
    StandardEntryClassCode.ATX: (0, 1),
    StandardEntryClassCode.BOC: (0, 0),
    StandardEntryClassCode.CCD: (0, 1),
    StandardEntryClassCode.CIE: (0, 1),
    StandardEntryClassCode.COR: (1, 1),
    StandardEntryClassCode.CTX: (0, 9999),
    StandardEntryClassCode.DNE: (1, 1),
    StandardEntryClassCode.ENR: (1, 9999),
    StandardEntryClassCode.IAT: (7, 12),
    StandardEntryClassCode.POP: (0, 0),
    StandardEntryClassCode.POS: (1, 1),
    StandardEntryClassCode.SHR: (1, 1),
    StandardEntryClassCode.MTE: (1, 1),
    StandardEntryClassCode.PPD: (0, 1),
    StandardEntryClassCode.RCK: (0, 0),
    StandardEntryClassCode.TEL: (0, 0),
    StandardEntryClassCode.TRC: (0, 0),
    StandardEntryClassCode.TRX: (1, 9999),
    StandardEntryClassCode.WEB: (0, 1),
    StandardEntryClassCode.XCK: (0, 0),
}


class Parser:
    def __init__(self) -> None:
        self.current_record_type: RecordTypeCode | None = None
        self.current_entry_class: StandardEntryClassCode | None = None
        self.current_mandatory_addenda: int = 0
        self.current_optional_addenda: int = 0
        self.eof: bool = False
        self.line_count: int = 0

    def get_record_class(self, record_type_code: RecordTypeCode) -> type[Record]:
        if record_type_code is RecordTypeCode.ENTRY_DETAIL:
            return _ENTRY_CLASS_MAP[self.current_entry_class]
        elif record_type_code is RecordTypeCode.ADDENDA:
            return _ADDENDA_CLASS_MAP[self.current_entry_class]
        else:
            return _RECORD_CLASS_MAP[record_type_code]

    def handle_record(self, record: Record) -> None:
        if record.record_type_code not in self._get_expected_record_type_codes():
            raise ValidationError("Unexpected record type")

        if record.record_type_code is not RecordTypeCode.ADDENDA:
            if self.current_mandatory_addenda != 0:
                raise ValueError("Missing mandatory addenda")
            self.current_mandatory_addenda, self.current_optional_addenda = 0, 0

        match record.record_type_code:
            case RecordTypeCode.BATCH_HEADER:
                assert isinstance(record, BatchHeader)
                self.current_entry_class = record.standard_entry_class_code

            case RecordTypeCode.BATCH_CONTROL:
                self.current_entry_class = None

            case RecordTypeCode.ENTRY_DETAIL:
                assert isinstance(record, DetailRecord)
                if record.addenda_record_indicator:
                    self.current_mandatory_addenda, self.current_optional_addenda = _ADDENDA_COUNT_MAP[
                        self.current_entry_class
                    ]
                    if self.current_mandatory_addenda + self.current_optional_addenda == 0:
                        raise ValueError("Addenda found, but no addenda are allowed")

            case RecordTypeCode.ADDENDA:
                self.current_mandatory_addenda = max(0, self.current_mandatory_addenda - 1)
                self.current_optional_addenda = max(0, self.current_optional_addenda - 1)

            case RecordTypeCode.FILE_CONTROL:
                self.eof = True

        self.current_record_type = record.record_type_code

    def _get_expected_record_type_codes(self) -> set[RecordTypeCode]:
        if self.current_mandatory_addenda > 0:
            return {RecordTypeCode.ADDENDA}
        elif self.current_optional_addenda > 0:
            return {
                RecordTypeCode.ADDENDA,
                RecordTypeCode.ENTRY_DETAIL,
                RecordTypeCode.BATCH_CONTROL,
            }
        else:
            return _PARSE_MAP[self.current_record_type]
