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
        return value.rstrip().encode("ascii") if value else b""

    def read(self, value: bytes) -> str | None:
        return value.decode("ascii").rstrip() or None


class IntConverter(Converter[int]):
    def write(self, value: int) -> bytes:
        return str(value).encode("ascii")

    def read(self, value: bytes) -> int:
        return int(value.decode("ascii"))


class DatetimeConverter(Converter[datetime | date]):
    def __init__(self, date_format: str) -> None:
        self._format = date_format

    def write(self, value: datetime | date | None) -> bytes:
        if value is None:
            return b""
        else:
            return value.strftime(self._format).encode("ascii")

    def read(self, value: bytes) -> datetime | date | None:
        decoded_value = value.decode("ascii").rstrip()
        if decoded_value:
            datetime_value = datetime.strptime(decoded_value, self._format)
            # TODO: make better
            if len(value) == 6:
                return datetime_value.date()
            else:
                return datetime.strptime(decoded_value, self._format)
        else:
            return None
