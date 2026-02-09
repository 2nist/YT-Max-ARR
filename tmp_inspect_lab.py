from pathlib import Path
lab = Path('test/test.mp3/10 Savoy Truffle_vamp_nnls-chroma_chordino_simplechord.lab')
output = Path('lab_parts.txt')
with lab.open('r') as fh, output.open('w') as out:
    for idx, line in enumerate(fh):
        if idx >= 20:
            break
        stripped = line.rstrip('\n')
        parts = stripped.split()
        out.write(f"{idx}: {parts}\n")
