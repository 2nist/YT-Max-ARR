import pytest
from tools.transposer import transpose_timeline


@pytest.mark.skipif(not pytest.importorskip('pychord'), reason='pychord required')
def test_transpose_simple():
    segments = [{'start': 0.0, 'end': 1.0, 'label': 'A:maj'}]
    out = transpose_timeline(segments, 2)
    assert out[0]['label'].startswith('B') or out[0]['label'].startswith('Bb')
