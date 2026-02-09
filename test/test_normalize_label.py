from tools.normalize_label import normalize_label


def test_normalize_basic():
    assert normalize_label('C') == 'C:maj'
    assert normalize_label('Cm') == 'C:min'
    assert normalize_label('Cmaj7') == 'C:maj7'
    assert normalize_label('N') == 'N'
    assert normalize_label(None) == 'N'
    assert normalize_label('Bb') == 'A#:maj'
