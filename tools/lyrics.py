from __future__ import annotations

import os
import re
from dataclasses import asdict, dataclass, field
from typing import Iterable, List, Mapping, Optional

import requests

_TIMESTAMP_RE = re.compile(r"\[(?P<minutes>\d+):(?P<seconds>\d{2})(?:[.:](?P<fraction>\d+))?\](?P<line>.*)")


class LyricsError(RuntimeError):
    pass


@dataclass(frozen=True)
class LyricLine:
    start: float
    text: str


@dataclass
class LyricsResult:
    provider: str
    title: str
    artist: str
    album: Optional[str]
    duration: Optional[float]
    raw: str
    lines: List[LyricLine]
    metadata: Mapping[str, object] = field(default_factory=dict)

    def to_dict(self) -> dict:
        result = {
            "provider": self.provider,
            "title": self.title,
            "artist": self.artist,
            "album": self.album,
            "duration": self.duration,
            "raw": self.raw,
            "lines": [asdict(line) for line in self.lines],
        }
        if self.metadata:
            result["metadata"] = dict(self.metadata)
        return result


def _parse_lrc(text: str) -> List[LyricLine]:
    lines: List[LyricLine] = []
    for raw in text.splitlines():
        raw = raw.strip()
        if not raw:
            continue
        match = _TIMESTAMP_RE.match(raw)
        if not match:
            continue
        minutes = int(match.group("minutes"))
        seconds = int(match.group("seconds"))
        fraction = match.group("fraction") or "0"
        subseconds = float(f"0.{fraction}")
        start = minutes * 60 + seconds + subseconds
        line_text = match.group("line").strip()
        lines.append(LyricLine(start=start, text=line_text))
    return lines


def _normalize_text(payload: dict) -> str:
    for key in ("syncedLyrics", "lyrics", "plainLyrics", "data"):
        candidate = payload.get(key)
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    return ""


def _extract_metadata(payload: dict) -> Mapping[str, object]:
    metadata_keys = {"metadata", "data", "info", "song", "syncedLyrics"}
    for key in metadata_keys:
        if key in payload and isinstance(payload[key], dict):
            return payload[key]
    return {}


def _build_result(provider: str, artist: str, title: str, album: Optional[str],
                  duration: Optional[float], payload: dict) -> LyricsResult:
    raw = _normalize_text(payload)
    lines = _parse_lrc(raw)
    metadata = payload if payload else {}
    return LyricsResult(
        provider=provider,
        title=payload.get("title", title),
        artist=payload.get("artist", artist),
        album=payload.get("album", album),
        duration=payload.get("duration", duration),
        raw=raw,
        lines=lines,
        metadata=metadata,
    )


def _http_get(url: str, params: Mapping[str, object]) -> dict:
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise LyricsError("lyrics provider request failed") from exc
    except Exception as exc:
        raise LyricsError("lyrics provider request failed") from exc
    if not resp.text:
        raise LyricsError("empty response from lyrics provider")
    try:
        return resp.json()
    except ValueError as exc:
        raise LyricsError("lyrics provider returned invalid JSON") from exc


class BaseProvider:
    name: str

    def fetch(self, *, artist: str, title: str, album: Optional[str],
              duration: Optional[float], timestamps: bool, metadata: bool) -> LyricsResult:
        raise NotImplementedError


class LyricaProvider(BaseProvider):
    name = "lyrica"
    base_url = os.environ.get("LYRICA_URL", "https://test-0k.onrender.com")

    def fetch(self, *, artist: str, title: str, album: Optional[str],
              duration: Optional[float], timestamps: bool, metadata: bool) -> LyricsResult:
        endpoint = f"{self.base_url.rstrip('/')}/lyrics/"
        params = {
            "artist": artist,
            "song": title,
        }
        if timestamps:
            params["timestamps"] = "true"
        if metadata:
            params["metadata"] = "true"
        if album:
            params["album"] = album
        if duration:
            params["duration"] = duration
        payload = _http_get(endpoint, params)
        return _build_result(self.name, artist, title, album, duration, payload)


class LRCLibProvider(BaseProvider):
    name = "lrclib"
    base_url = os.environ.get("LRCLIB_URL", "https://lrclib.net/api")

    def fetch(self, *, artist: str, title: str, album: Optional[str],
              duration: Optional[float], timestamps: bool, metadata: bool) -> LyricsResult:
        if album is None or duration is None:
            raise LyricsError("LRCLib requires album and duration")
        endpoint = f"{self.base_url.rstrip('/')}/get"
        params = {
            "track_name": title,
            "artist_name": artist,
            "album_name": album,
            "duration": int(duration)
        }
        payload = _http_get(endpoint, params)
        return _build_result(self.name, artist, title, album, duration, payload)


_PROVIDER_MAP = {
    LyricaProvider.name: LyricaProvider(),
    LRCLibProvider.name: LRCLibProvider(),
}


def get_provider(name: str) -> BaseProvider:
    provider = _PROVIDER_MAP.get(name)
    if not provider:
        raise LyricsError(f"unsupported lyrics provider: {name}")
    return provider


def fetch_lyrics(provider_name: str, artist: str, title: str, album: Optional[str] = None,
                 duration: Optional[float] = None, *, timestamps: bool = True,
                 metadata: bool = True) -> LyricsResult:
    provider = get_provider(provider_name)
    return provider.fetch(
        artist=artist,
        title=title,
        album=album,
        duration=duration,
        timestamps=timestamps,
        metadata=metadata,
    )
