"""Adapter to run madmom chord detectors and return standardized segments."""
from __future__ import annotations

from typing import Dict, List


def analyze_with_madmom(audio_path: str) -> Dict:
    try:
        from madmom.features.chords import CNNChordFeatureProcessor, CRFChordRecognitionProcessor
        from madmom.processors import SequentialProcessor
    except Exception as e:  # pragma: no cover - external dependency
        raise RuntimeError("madmom not installed; install 'madmom' to use this backend") from e

    proc = SequentialProcessor([CNNChordFeatureProcessor(), CRFChordRecognitionProcessor()])
    segments_arr = proc(audio_path)  # returns Nx3 np array
    out_segments: List[Dict] = []
    for seg in segments_arr:
        start, end, label = float(seg[0]), float(seg[1]), str(seg[2])
        out_segments.append({'start': start, 'end': end, 'label': label, 'raw_label': label, 'confidence': None})
    return {'file': audio_path, 'tool': 'madmom', 'tool_version': None, 'segments': out_segments, 'metadata': None}
