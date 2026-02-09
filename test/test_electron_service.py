import os
import sys
import subprocess


def test_helper_runs_version():
    script = os.path.join(os.path.dirname(__file__), '..', 'tools', 'electron_service.py')
    script = os.path.normpath(script)
    res = subprocess.run([sys.executable, script, '--version'], capture_output=True, text=True)
    assert res.returncode == 0
    # Should print a version string
    assert res.stdout.strip()
