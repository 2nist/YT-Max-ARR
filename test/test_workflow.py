from pathlib import Path
from unittest.mock import Mock, patch

import json
import pytest

from tools.lyrics import LyricsResult
from tools.workflow import ElectronService, Workflow, ElectronWorkflowError, main


DOWNLOAD_EVENTS = [
    {"type": "started", "url": "https://example.com"},
    {"type": "finished", "info": {
        "requested_downloads": [{"filepath": "/tmp/downloaded.mp3"}]
    }}
]

ANALYZE_EVENTS = [
    {"type": "started", "action": "analyze"},
    {"type": "finished", "action": "analyze", "result_file": "/tmp/downloaded.chords.json"}
]


def test_download_returns_path():
    with patch.object(ElectronService, "run", return_value=DOWNLOAD_EVENTS) as mocked_run:
        workflow = Workflow()
        path, info = workflow.download("https://example.com", outdir="/tmp", quality="320")
        assert path == Path("/tmp/downloaded.mp3")
        assert info["requested_downloads"][0]["filepath"] == "/tmp/downloaded.mp3"
        args = mocked_run.call_args.args[0]
        assert args[0:2] == ["download", "https://example.com"]
        assert "--quality" in args
        assert "320" in args
        assert "--outdir" in args


def test_analyze_returns_result():
    with patch.object(ElectronService, "run", return_value=ANALYZE_EVENTS) as mocked_run:
        workflow = Workflow()
        result = workflow.analyze("/tmp/downloaded.mp3", backend="chordino", out_json="/tmp/x.json", transpose=2)
        assert result == Path("/tmp/downloaded.chords.json")
        args = mocked_run.call_args.args[0]
        assert args[0:2] == ["analyze", "/tmp/downloaded.mp3"]
        assert "--out" in args and "/tmp/x.json" in args
        assert "--transpose" in args and "2" in args


def test_download_requires_file_info():
    events = [{"type": "finished", "info": {}}]
    with patch.object(ElectronService, "run", return_value=events):
        workflow = Workflow()
        try:
            workflow.download("https://example.com")
            raise AssertionError("expected ElectronWorkflowError")
        except ElectronWorkflowError:
            pass


def test_parse_events_rejects_invalid_json():
    with pytest.raises(ElectronWorkflowError):
        ElectronService._parse_events("not a json line")


def test_cli_requires_url_or_input():
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2


def test_main_download_and_analyze(monkeypatch, tmp_path):
    mock_workflow = Mock()
    mock_workflow.download.return_value = (tmp_path / "audio.mp3", {})
    mock_workflow.analyze.return_value = tmp_path / "audio.chords.json"
    monkeypatch.setattr("tools.workflow.Workflow", lambda *args, **kwargs: mock_workflow)

    result = main(["--url", "https://example.com", "--out", str(tmp_path / "out.json")])
    assert result == 0
    mock_workflow.download.assert_called_once()
    mock_workflow.analyze.assert_called_once_with(
        tmp_path / "audio.mp3",
        backend="chordino",
        out_json=tmp_path / "out.json",
        transpose=None)

def test_main_writes_lyrics(monkeypatch, tmp_path):
    mock_workflow = Mock()
    metadata = {"title": "Song", "artist": "Sweep", "album": "Album", "duration": 128}
    mock_workflow.download.return_value = (tmp_path / "audio.mp3", metadata)
    mock_workflow.analyze.return_value = tmp_path / "audio.chords.json"
    lyrics_result = LyricsResult(
        provider="lyrica",
        title="Song",
        artist="Sweep",
        album="Album",
        duration=128,
        raw="[00:01.00]Lyrics",
        lines=[])
    mock_workflow.fetch_lyrics.return_value = lyrics_result
    monkeypatch.setattr("tools.workflow.Workflow", lambda *args, **kwargs: mock_workflow)

    lyrics_path = tmp_path / "lyrics.json"
    result = main([
        "--url", "https://example.com",
        "--lyrics-provider", "lyrica",
        "--lyrics-out", str(lyrics_path)
    ])
    assert result == 0
    mock_workflow.fetch_lyrics.assert_called_once_with("lyrica", "Sweep", "Song", album="Album", duration=128)
    data = json.loads(lyrics_path.read_text())
    assert data["provider"] == "lyrica"
