from collections.abc import Iterable

from nacho.model.constant import PADDING_RECORD
from nacho.model.record import Record
from nacho.processor.parsing.parser import Parser
from nacho.processor.util import write_record


class Processor:
    def __init__(self) -> None:
        pass

    def parse_lines(self, lines: Iterable[bytes]) -> Iterable[Record]:
        parser = Parser()

        yield from parser.parse_lines(lines)

    def write_lines(self, records: Iterable[Record]) -> Iterable[bytes]:
        line_count = 0
        for record in records:
            yield write_record(record)
            line_count += 1

        for _ in range(10 - (line_count % 10)):
            yield PADDING_RECORD
