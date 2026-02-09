"""Label normalization utilities for chord labels.

Functions:
- normalize_label(raw_label: str, prefer_sharps: bool = True) -> str

The canonical form used is "Root:quality" (e.g., "C:maj", "A:min7", "N").
"""
from __future__ import annotations

import re
from typing import Optional

# Canonical sharp names for semitones 0..11
_SHARP_NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
_FLAT_EQUIV = {'Db': 'C#', 'Eb': 'D#', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#'}

_quality_aliases = {
    '': 'maj',
    'maj': 'maj',
    'major': 'maj',
    'M': 'maj',
    'm': 'min',
    'min': 'min',
    'minor': 'min',
}

_chord_re = re.compile(r"^(?P<root>[A-G][b#]?)(?P<qual>.*)$")


def _normalize_root(root: str, prefer_sharps: bool = True) -> str:
    # Normalize flats to sharps if requested
    root = root.replace('\u266D', 'b')  # handle unicode flat
    if root in _FLAT_EQUIV:
        return _FLAT_EQUIV[root] if prefer_sharps else root
    # If already sharp or natural, keep it
    return root


def _normalize_quality(q: str) -> str:
    # Quick normalization for common qualities
    q = q.strip()
    if not q:
        return 'maj'
    q = q.replace('(', '').replace(')', '')
    # Standardize obvious tokens
    q_lower = q.lower()
    for a, canon in _quality_aliases.items():
        if q_lower == a:
            return canon
    # Basic mapping heuristics
    if q_lower.startswith('maj'):
        return 'maj' + q[3:]
    if q_lower.startswith('m') and not q_lower.startswith('maj'):
        return 'min' + q[1:]
    # Strip leading separators
    q = q.lstrip(':').lstrip('.').lstrip('-')
    return q or 'maj'


def normalize_label(raw_label: Optional[str], prefer_sharps: bool = True) -> str:
    """Normalize a raw chord label into canonical `Root:quality` or 'N'.

    Examples:
      'Cm' -> 'C:min'
      'Cmaj7' -> 'C:maj7'
      'C' -> 'C:maj'
      'N' or 'no_chord' -> 'N'
    """
    if raw_label is None:
        return 'N'
    s = str(raw_label).strip()
    if not s:
        return 'N'
    # Common no-chord tokens
    if s.upper() in ('N', 'NO_CHORD', 'NOCHORD', 'NC'):
        return 'N'
    m = _chord_re.match(s)
    if not m:
        return 'N'
    root = m.group('root')
    qual = m.group('qual')
    root_norm = _normalize_root(root, prefer_sharps=prefer_sharps)
    qual_norm = _normalize_quality(qual)
    return f"{root_norm}:{qual_norm}"
