# electron_service helper

A small helper script intended to be bundled with an Electron app to run yt-dlp locally and emit structured JSON events.

Usage examples:

- Print yt-dlp version

  python tools/electron_service.py --version

- Download an MP3 to Downloads

  python tools/electron_service.py download "https://www.youtube.com/watch?v=..." --outdir ~/Downloads --quality 192

Event messages (JSON lines on stdout):

- {"type":"started", "url":...}
- {"type":"progress", "status": { ... }}  # progress dict from yt-dlp
- {"type":"finished", "info": { ... }}
- {"type":"error", "message": "..."}
- {"type":"cancelled"}

This file is a starting point for Electron integration. It intentionally keeps logic simple and local.

Analyze audio / chord timelines

- Run detection on an audio file or a precomputed Chordino `.lab` file and write normalized JSON:

  python tools/electron_service.py analyze /path/to/song.mp3 --backend madmom --out song.chords.json

- Use Chordino `.lab` as input if you produced it with Sonic Annotator:

  python tools/electron_service.py analyze /path/to/song.lab --backend chordino --out song.chords.json

- Transpose and also generate a MIDI file (requires `pychord` + `pretty_midi`):

  python tools/electron_service.py analyze song.lab --backend chordino --out song.json --transpose 2

The output JSON follows a compact timeline schema; see the project docs for schema details.
