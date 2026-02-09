#!/usr/bin/env python3
"""Simple helper for Electron apps to download audio as MP3 using yt-dlp's Python API.

Usage examples:
  python tools/electron_service.py --version
  python tools/electron_service.py download "<URL>" --outdir ~/Downloads --quality 192 --ffmpeg-path /path/to/ffmpeg

This helper emits JSON lines to stdout for structured events. Events:
  {"type":"started","url":...}
  {"type":"progress","status":{...}}  # progress hook dict from yt-dlp
  {"type":"finished","info":{...}}
  {"type":"error","message":...}
  {"type":"cancelled"}

The helper is intentionally small and dependency-free beyond yt-dlp and Python's stdlib.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import signal
import sys
from typing import Optional
# Optional analysis backends (may be absent)
try:
    from tools.parsers import parse_lab, analyze_with_cord, analyze_with_madmom
except Exception:
    parse_lab = None
    analyze_with_cord = None
    analyze_with_madmom = None

try:
    from tools.normalize_label import normalize_label
except Exception:
    def normalize_label(x): return x

try:
    from tools.transposer import transpose_timeline, export_to_midi
except Exception:
    transpose_timeline = None
    export_to_midi = None

try:
    from yt_dlp import YoutubeDL
    from yt_dlp.version import __version__ as YTDLP_VERSION
except Exception as e:  # pragma: no cover - import errors are surfaced to user
    print(json.dumps({"type": "error", "message": f"yt_dlp import error: {e}"}), file=sys.stderr)
    sys.exit(2)


LOG = logging.getLogger("electron_service")

# Global to allow signal handler to gracefully stop
_current_ydl: Optional[YoutubeDL] = None
_interrupted = False


def _print_json(obj: dict) -> None:
    print(json.dumps(obj, default=str), flush=True)


def _signal_handler(signum, frame):
    global _interrupted
    _interrupted = True
    _print_json({"type": "cancelled"})
    # Best-effort: attempt to stop ongoing extraction by raising KeyboardInterrupt
    # The running yt-dlp call will typically respond to this.
    raise KeyboardInterrupt()


def _progress_hook(d):
    # d is the progress dict from yt-dlp
    _print_json({"type": "progress", "status": d})


def run_download(url: str, outdir: Optional[str] = None, template: Optional[str] = None,
                 quality: str = "192", ffmpeg_path: Optional[str] = None,
                 simulate: bool = False, prefer_ffmpeg: bool = True):
    global _current_ydl

    if outdir:
        os.makedirs(outdir, exist_ok=True)

    outtmpl = template or "% (title)s.%(ext)s"
    if outdir:
        outtmpl = os.path.join(outdir, outtmpl)

    postprocessors = [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': str(quality),
    }]

    opts = {
        'format': 'bestaudio/best',
        'postprocessors': postprocessors,
        'outtmpl': outtmpl,
        'progress_hooks': [_progress_hook],
        'quiet': True,
        'ignoreerrors': False,
    }

    if ffmpeg_path:
        opts['ffmpeg_location'] = ffmpeg_path

    if simulate:
        opts['skip_download'] = True

    _print_json({"type": "started", "url": url, "outtmpl": outtmpl})

    try:
        _current_ydl = YoutubeDL(opts)
        info = _current_ydl.extract_info(url, download=(not simulate))
        _print_json({"type": "finished", "info": info})
        return 0
    except KeyboardInterrupt:
        _print_json({"type": "cancelled"})
        return 130
    except Exception as e:
        LOG.exception("Download failed")
        print(json.dumps({"type": "error", "message": str(e)}), file=sys.stderr)
        return 1
    finally:
        _current_ydl = None


def run_analyze(input_path: str, backend: str = 'madmom', out: Optional[str] = None, transpose: Optional[int] = None):
    _print_json({"type": "started", "action": "analyze", "file": input_path, "backend": backend})
    try:
        if backend == 'chordino':
            if parse_lab is None:
                raise RuntimeError("chordino parser not available (generate a .lab with sonic-annotator)")
            result = parse_lab(input_path)
        elif backend == 'cor_d':
            if analyze_with_cord is None:
                raise RuntimeError("cor-D backend not available")
            result = analyze_with_cord(input_path)
        elif backend == 'madmom':
            if analyze_with_madmom is None:
                raise RuntimeError("madmom backend not available")
            result = analyze_with_madmom(input_path)
        else:
            raise RuntimeError(f"unknown backend: {backend}")

        # Normalize labels if present
        for seg in result.get('segments', []):
            seg['label'] = normalize_label(seg.get('raw_label') or seg.get('label'))

        # Optionally transpose and export midi
        if transpose:
            if transpose_timeline is None:
                raise RuntimeError("pychord not installed for transposition")
            result['segments'] = transpose_timeline(result['segments'], int(transpose))
            if out:
                midi_name = f"{out.rsplit('.',1)[0]}.transposed.{int(transpose)}.mid"
                export_to_midi(result['segments'], midi_name)
                result.setdefault('metadata', {})['transposed_midi'] = midi_name

        outpath = out or (input_path + '.chords.json')
        with open(outpath, 'w') as fh:
            json.dump(result, fh, default=str)

        _print_json({"type": "finished", "action": "analyze", "result_file": outpath})
        return 0
    except Exception as e:
        LOG.exception("Analyze failed")
        _print_json({"type": "error", "message": str(e)})
        return 1


def main(argv=None):
    parser = argparse.ArgumentParser(prog="electron_service", description="yt-dlp helper for Electron apps")
    parser.add_argument('--version', action='store_true', help='Print yt-dlp version and exit')

    sub = parser.add_subparsers(dest='cmd')

    p = sub.add_parser('download', help='Download a URL as MP3')
    p.add_argument('url', help='URL to download')
    p.add_argument('--outdir', help='Output directory')
    p.add_argument('--template', help='Filename template (defaults to "%%(title)s.%%(ext)s")')
    p.add_argument('--quality', default='192', help='Audio quality for FFmpeg (e.g., 128, 192)')
    p.add_argument('--ffmpeg-path', dest='ffmpeg_path', help='Path to ffmpeg binary')
    p.add_argument('--simulate', action='store_true', help='Run in simulate mode (no download)')

    a = sub.add_parser('analyze', help='Analyze audio or .lab to produce chord timeline JSON')
    a.add_argument('input', help='Input audio file (.mp3/.wav) or chordino .lab file')
    a.add_argument('--backend', choices=['madmom','cor_d','chordino'], default='madmom', help='Backend to use')
    a.add_argument('--out', help='Output JSON path')
    a.add_argument('--transpose', type=int, help='Transpose semitones to apply (optional)')

    args = parser.parse_args(argv)

    if args.version:
        print(YTDLP_VERSION)
        return 0

    if not args.cmd:
        parser.print_help()
        return 2

    # Install signal handlers for graceful cancellation
    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)

    if args.cmd == 'download':
        return run_download(args.url, outdir=args.outdir, template=args.template,
                            quality=args.quality, ffmpeg_path=args.ffmpeg_path,
                            simulate=args.simulate)

    if args.cmd == 'analyze':
        return run_analyze(args.input, backend=args.backend, out=args.out, transpose=args.transpose)

    parser.print_help()
    return 2


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    sys.exit(main())
