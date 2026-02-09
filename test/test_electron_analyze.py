import os
import sys
import subprocess
import json

def test_analyze_chordino(tmp_path):
    lab = tmp_path / "sample.lab"
    lab.write_text("0.0 1.0 C:maj\n1.0 2.0 G:maj\n")
    out = tmp_path / "out.json"
    script = os.path.join(os.path.dirname(__file__), '..', 'tools', 'electron_service.py')
    script = os.path.normpath(script)
    res = subprocess.run([sys.executable, script, 'analyze', str(lab), '--backend', 'chordino', '--out', str(out)], capture_output=True, text=True)
    assert res.returncode == 0
    assert out.exists()
    data = json.loads(out.read_text())
    assert data['tool'] == 'chordino'
    assert len(data['segments']) == 2
