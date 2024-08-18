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
    def __init__(self, date_format: str, time_format: str | None = None) -> None:
        self._date_format = date_format
        self._time_format = time_format

    def write(self, value: datetime | date | None) -> bytes:
        # TODO: less hacky
        if value is None:
            return b""
        elif isinstance(value, datetime):
            return value.strftime(self._date_format + self._time_format).encode("ascii")
        else:
            return value.strftime(self._date_format).encode("ascii")

    def read(self, value: bytes) -> datetime | date | None:
        # TODO: less hacky
        decoded_value = value.decode("ascii").rstrip()
        if decoded_value:
            if len(decoded_value) == len(self._date_format):
                return datetime.strptime(decoded_value, self._date_format).date()
            else:
                return datetime.strptime(decoded_value, self._date_format + self._time_format)
        else:
            return None
