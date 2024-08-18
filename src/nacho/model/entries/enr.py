from dataclasses import dataclass

from nacho.model.record import CommonAddendaRecord


@dataclass(kw_only=True)
class ENRAddendaRecord(CommonAddendaRecord):
    pass
