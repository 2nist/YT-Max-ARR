"""Utilities to transpose chord timelines and export MIDI files."""
from __future__ import annotations

from typing import Dict, List


def transpose_timeline(segments: List[Dict], semitones: int) -> List[Dict]:
    try:
        from pychord import Chord
    except Exception as e:  # pragma: no cover - optional dependency
        raise RuntimeError("pychord is required for transposition. Install 'pychord' via pip.") from e

    out = []
    for s in segments:
        label = s.get('label', 'N')
        if label == 'N':
            s2 = dict(s)
            s2['transposed_semitones'] = semitones
            out.append(s2)
            continue
        try:
            c = Chord(label)
            c.transpose(semitones)
            new_label = str(c)
        except Exception:
            # If parsing fails, leave it unchanged
            new_label = label
        s2 = dict(s)
        s2['label'] = new_label
        s2['transposed_semitones'] = semitones
        out.append(s2)
    return out


def export_to_midi(segments: List[Dict], filename: str, program: int = 0) -> None:
    try:
        import pretty_midi
        from pychord import Chord
    except Exception as e:  # pragma: no cover - optional dependency
        raise RuntimeError("pretty_midi and pychord are required to export MIDI. Install them via pip.") from e

    pm = pretty_midi.PrettyMIDI()
    inst = pretty_midi.Instrument(program=program)

    for seg in segments:
        label = seg.get('label', 'N')
        if label == 'N':
            continue
        try:
            c = Chord(label)
            notes = c.components_with_pitch(root_pitch=48)  # default octave
            for nn in notes:
                pitch = pretty_midi.note_name_to_number(nn)
                inst.notes.append(pretty_midi.Note(velocity=80, pitch=pitch, start=seg['start'], end=seg['end']))
        except Exception:
            continue
    pm.instruments.append(inst)
    pm.write(filename)
