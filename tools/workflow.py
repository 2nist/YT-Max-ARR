from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from tools.lyrics import LyricsError, LyricsResult, fetch_lyrics


class ElectronWorkflowError(RuntimeError):
    pass


@dataclass(frozen=True)
class ElectronService:
    python: Path = Path(sys.executable)
    script: Path = Path(__file__).resolve().parent / "electron_service.py"

    def run(self, args: Sequence[str], extra_env: Mapping[str, str] | None = None) -> list[dict]:
        cmd = [str(self.python), str(self.script)] + list(args)
        env = dict(os.environ)
        if extra_env:
            env.update(extra_env)
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        if result.returncode != 0:
            raise ElectronWorkflowError(
                f"command failed: {cmd}\n" f"stdout: {result.stdout}\nstderr: {result.stderr}")
        return self._parse_events(result.stdout)

    @staticmethod
    def _parse_events(stdout: str) -> list[dict]:
        events: list[dict] = []
        for line in stdout.splitlines():
            if not line.strip():
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ElectronWorkflowError(f"invalid JSON from helper: {line}") from exc
        return events


class Workflow:
    def __init__(self, service: ElectronService | None = None):
        self.service = service or ElectronService()

    def download(self, url: str, outdir: Path | str | None = None, quality: str = "192",
                 ffmpeg_path: str | None = None, template: str | None = None,
                 simulate: bool = False) -> tuple[Path, dict]:
        if not url:
            raise ElectronWorkflowError("url is required when download is requested")
        outdir_path = Path(outdir) if outdir else Path.cwd()
        args = ["download", url, "--quality", quality, "--outdir", str(outdir_path)]
        if template:
            args.extend(["--template", template])
        if ffmpeg_path:
            args.extend(["--ffmpeg-path", ffmpeg_path])
        if simulate:
            args.append("--simulate")
        events = self.service.run(args)
        info_event = next((e for e in events if e.get("type") == "finished"), None)
        if not info_event:
            raise ElectronWorkflowError("download did not finish successfully")
        info = info_event.get("info") or {}
        downloads = info.get("requested_downloads") or []
        if not downloads:
            raise ElectronWorkflowError("download finished without file information")
        destination = downloads[0].get("filepath")
        if not destination:
            raise ElectronWorkflowError("missing filepath in download info")
        return Path(destination), info

    def analyze(self, input_path: Path | str, backend: str = "chordino",
                out_json: Path | str | None = None, transpose: int | None = None) -> Path:
        input_path = Path(input_path)
        args = ["analyze", str(input_path), "--backend", backend]
        if out_json:
            args.extend(["--out", str(out_json)])
        if transpose is not None:
            args.extend(["--transpose", str(transpose)])
        events = self.service.run(args)
        finished = next((e for e in events if e.get("type") == "finished" and e.get("action") == "analyze"), None)
        if not finished:
            raise ElectronWorkflowError("analyze did not finish successfully")
        result_path = finished.get("result_file")
        if not result_path:
            raise ElectronWorkflowError("analyze output path missing")
        return Path(result_path)

    def fetch_lyrics(self, provider: str, artist: str, title: str, album: str | None = None,
                     duration: float | None = None) -> LyricsResult:
        try:
            return fetch_lyrics(provider, artist, title, album=album, duration=duration)
        except LyricsError as exc:
            raise ElectronWorkflowError(f"lyrics lookup failed: {exc}") from exc


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download + analyze workflow")
    parser.add_argument("--url", help="YouTube or other URL to download", default=None)
    parser.add_argument("--input", help="Existing audio or .lab file to analyze", default=None)
    parser.add_argument("--outdir", help="Directory to store downloads", default=None)
    parser.add_argument("--quality", default="192", help="FFmpeg quality for MP3 extraction")
    parser.add_argument("--template", help="Filename template for downloads")
    parser.add_argument("--ffmpeg-path", help="Path to ffmpeg binary")
    parser.add_argument("--simulate", action="store_true", help="Do not actually download")
    parser.add_argument("--backend", choices=["madmom", "cor_d", "chordino"], default="chordino")
    parser.add_argument("--out", dest="out_json", help="Path to write chord JSON")
    parser.add_argument("--transpose", type=int, help="Transpose semitones")
    parser.add_argument("--lyrics-provider", choices=["lyrica", "lrclib"], help="Fetch lyrics metadata")
    parser.add_argument("--lyrics-artist", help="Override artist metadata")
    parser.add_argument("--lyrics-title", help="Override song title metadata")
    parser.add_argument("--lyrics-album", help="Override album metadata (LRCLib requires it)")
    parser.add_argument("--lyrics-duration", type=float, help="Override duration (seconds)")
    parser.add_argument("--lyrics-out", help="Path to write lyrics metadata JSON")

    args = parser.parse_args(argv)
    workflow = Workflow()
    audio_path: Path | None = None
    download_info: dict | None = None
    if args.input:
        audio_path = Path(args.input)
    elif args.url:
        audio_path, download_info = workflow.download(
            args.url, outdir=args.outdir, quality=args.quality,
            ffmpeg_path=args.ffmpeg_path, template=args.template, simulate=args.simulate)
    else:
        parser.error("either --url or --input must be provided")

    output_json = Path(args.out_json) if args.out_json else Path(audio_path).with_suffix(".chords.json")
    result = workflow.analyze(audio_path, backend=args.backend, out_json=output_json, transpose=args.transpose)
    print(f"chord timeline available at {result}")

    if args.lyrics_provider:
        info_source = download_info or {}
        artist = args.lyrics_artist or info_source.get("artist") or info_source.get("uploader")
        title = args.lyrics_title or info_source.get("title") or audio_path.stem
        album = args.lyrics_album or info_source.get("album") or info_source.get("album_name")
        duration = args.lyrics_duration or info_source.get("duration")
        if artist is None or title is None:
            raise ElectronWorkflowError("lyrics lookup requires artist and title metadata")
        lyrics_result = workflow.fetch_lyrics(args.lyrics_provider, artist, title, album=album, duration=duration)
        lyrics_path = Path(args.lyrics_out) if args.lyrics_out else result.with_suffix(".lyrics.json")
        lyrics_path.write_text(json.dumps(lyrics_result.to_dict(), ensure_ascii=False))
        print(f"lyrics metadata saved at {lyrics_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
