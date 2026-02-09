"""Wrapper to analyze audio using cor-D's chord_analysis if available.

This file tries to import a `chord_analysis` module and call a standard
`extract_chords`-style function. If cor-D is not present, the function raises
an informative error.
"""
from __future__ import annotations

from typing import Dict, List


def analyze_with_cord(audio_path: str) -> Dict:
    try:
        # cor-D's chord_analysis.py may expose an `extract_chords` function
        import chord_analysis
    except Exception as e:  # pragma: no cover - depends on external project
        raise RuntimeError("cor-D not available: install the cor-D repo or make chord_analysis importable") from e

    # Attempt expected function names; adapt if cor-D uses others
    if hasattr(chord_analysis, 'extract_chords'):
        segments = chord_analysis.extract_chords(audio_path)
        # Expect segments list of tuples (label, start, end)
        out_segments: List[Dict] = []
        for s in segments:
            if len(s) >= 3:
                label, start, end = s[0], float(s[1]), float(s[2])
            else:
                continue
            out_segments.append({'start': start, 'end': end, 'label': label, 'raw_label': label, 'confidence': None})
        return {'file': audio_path, 'tool': 'cor_d', 'tool_version': None, 'segments': out_segments, 'metadata': None}

    raise RuntimeError('cor-D chord extraction function not found')
