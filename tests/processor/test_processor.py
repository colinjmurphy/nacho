from collections.abc import Iterable
from importlib import resources
from importlib.resources.abc import Traversable

import pytest

from nacho.processor.processor import Processor


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    if metafunc.definition.name == "test_roundtrip_sample_files":
        argvalues = []
        ids = []

        with resources.files() / "../test_data/sample_files" as path:
            for f in _find_files(path):
                argvalues.append(f)
                ids.append(f.name)
        metafunc.parametrize("ach_file", argvalues, ids=ids)


def test_roundtrip_sample_files(ach_file: Traversable) -> None:
    processor = Processor()

    lines = ach_file.read_bytes().splitlines()
    try:
        records = list(processor.parse_lines(lines))
    except Exception as e:
        raise ValueError(f"Error parsing records from {ach_file}") from e

    output = b"\n".join(processor.write_lines(records))
    assert output == ach_file.read_bytes()


def test_processor_file() -> None:
    file_path = "gs/domestic_debit.ach"

    processor = Processor()

    with resources.files() / f"../test_data/sample_files/{file_path}" as file:
        lines = file.read_bytes().splitlines()
        try:
            records = list(processor.parse_lines(lines))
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
