from pathlib import Path
from typing import IO, Self


class ACHFile:
    def __init__(self, file: IO[bytes]):
        self._file = file

    @classmethod
    def from_file(cls, file: IO[bytes]) -> Self:
        yield cls(file)

    @classmethod
    def from_path(cls, path: Path) -> Self:
        with path.open("rb+") as f:
            yield cls.from_file(f)
