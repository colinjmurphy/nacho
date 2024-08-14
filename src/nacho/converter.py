from abc import ABC, abstractmethod
from datetime import date, datetime


class Converter[T](ABC):
    @abstractmethod
    def write(self, value: T) -> bytes:
        pass

    @abstractmethod
    def read(self, value: bytes) -> T:
        pass


class StrConverter(Converter[str]):
    def write(self, value: str | None) -> bytes:
        return value.lstrip().encode('ascii') if value else b''

    def read(self, value: bytes) -> str | None:
        return value.decode('ascii').lstrip() or None


class IntConverter(Converter[int]):
    def write(self, value: int) -> bytes:
        return str(value).encode('ascii')

    def read(self, value: bytes) -> int:
        return int(value.decode('ascii'))


class DatetimeConverter(Converter[datetime | date]):
    def __init__(self, date_format: str):
        self._format = date_format

    def write(self, value: datetime | date) -> bytes:
        return value.strftime(self._format).encode('ascii')

    def read(self, value: bytes) -> datetime | date:
        return datetime.strptime(value.decode('ascii'), self._format)
