"""Parser for Chordino (sonic-annotator .lab) output."""
from __future__ import annotations

from typing import Dict, List
from tools.normalize_label import normalize_label


def parse_lab(lab_path: str, source_file: str | None = None) -> Dict:
    """Parse a .lab file produced by Sonic Annotator (Chordino).

    Returns a dict matching the standard chord timeline schema.
    """
    segments: List[Dict] = []
    with open(lab_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split(None, 2)
            if len(parts) < 3:
                # some outputs may be: start end label
                continue
            s, e, label = parts
            label_norm = normalize_label(label)
            segments.append({
                'start': float(s),
                'end': float(e),
                'label': label_norm,
                'raw_label': label,
                'confidence': None,
            })
    return {
        'file': source_file or lab_path,
        'tool': 'chordino',
        'tool_version': None,
        'segments': segments,
        'metadata': None,
    }
