from importlib import resources

from nacho.processor.processor import Processor


def test_processor() -> None:
    processor = Processor()

    with resources.files() / "../test_data/sample_file.ach" as path:
        lines = path.read_bytes().splitlines()
        records = [r for r in processor.parse_lines(lines)]

        output = processor.write_lines(records)
        assert output == path.read_bytes()
