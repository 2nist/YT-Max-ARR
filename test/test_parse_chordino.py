import tempfile
from tools.parsers.chordino import parse_lab


def test_parse_lab(tmp_path):
    content = """0.000000 1.600000 F:maj
1.600000 2.500000 A:maj
2.500000 4.100000 D:min
"""
    p = tmp_path / "sample.lab"
    p.write_text(content)
    result = parse_lab(str(p))
    assert result['tool'] == 'chordino'
    assert len(result['segments']) == 3
    assert result['segments'][2]['label'] == 'D:min'
