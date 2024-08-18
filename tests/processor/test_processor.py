from importlib import resources
from importlib.resources.abc import Traversable
from typing import Iterable

from nacho.processor.processor import Processor


def test_processor() -> None:
    processor = Processor()

    with resources.files() / "../test_data/sample_files" as path:
        for file in _find_files(path):
            lines = file.read_bytes().splitlines()
            try:
                records = [r for r in processor.parse_lines(lines)]
            except Exception as e:
                raise ValueError(f"Error parsing records from {file}") from e

            output = b"\n".join(processor.write_lines(records))
            assert output == file.read_bytes()


def test_processor_file() -> None:
    file_path = "ach_pro/ccd_addenda.ach"

    processor = Processor()

    with resources.files() / f"../test_data/sample_files/{file_path}" as file:
        lines = file.read_bytes().splitlines()
        try:
            records = [r for r in processor.parse_lines(lines)]
        except Exception as e:
            raise ValueError(f"Error parsing records from {file}") from e

        output = b"\n".join(processor.write_lines(records))
        assert output == file.read_bytes()


def _find_files(traversable: Traversable) -> Iterable[Traversable]:
    for r in traversable.iterdir():
        if r.is_file() and r.name.endswith(".ach"):
            yield r
        elif r.is_dir():
            yield from _find_files(r)
