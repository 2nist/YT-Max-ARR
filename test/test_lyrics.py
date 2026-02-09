from unittest.mock import Mock, patch

import json
import pytest

from tools.lyrics import LyricsError, fetch_lyrics


def _mock_response(payload):
    resp = Mock()
    resp.raise_for_status.return_value = None
    resp.text = json.dumps(payload)
    resp.json.return_value = payload
    return resp


def test_fetch_lyrica_parses_timestamped_lines():
    payload = {"syncedLyrics": "[00:00.00]One\n[00:05.50]Two", "metadata": {"mood": "happy"}}
    with patch("tools.lyrics.requests.get", return_value=_mock_response(payload)) as mocked:
        result = fetch_lyrics("lyrica", "Artist", "Song", album="Album", duration=120)
        assert result.provider == "lyrica"
        assert len(result.lines) == 2
        assert result.lines[0].text == "One"
        assert result.metadata["metadata"]["mood"] == "happy"
        mocked.assert_called_once()


def test_fetch_lyrica_raises_when_downstream_fails():
    resp = Mock()
    resp.raise_for_status.side_effect = Exception("boom")
    with patch("tools.lyrics.requests.get", return_value=resp):
        with pytest.raises(LyricsError):
            fetch_lyrics("lyrica", "Artist", "Song")


def test_fetch_lrclib_requires_album_and_duration():
    with pytest.raises(LyricsError):
        fetch_lyrics("lrclib", "Artist", "Song")


def test_fetch_lrclib_calls_api():
    payload = {"syncedLyrics": "[00:01.00]Line"}
    with patch("tools.lyrics.requests.get", return_value=_mock_response(payload)) as mocked:
        result = fetch_lyrics("lrclib", "Artist", "Song", album="Album", duration=200.0)
        assert result.provider == "lrclib"
        assert len(result.lines) == 1
        mocked.assert_called_once()


def test_unsupported_provider():
    with pytest.raises(LyricsError):
        fetch_lyrics("unknown", "Artist", "Song")
