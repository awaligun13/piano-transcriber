import os
import tempfile
from notes import Note
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from cleanup import filter_notes, track_beats, make_time_to_beat, quantize, assign_hands


from arrange import (arpeggio, octave_arpeggio,octave_chord,octave_rollout,waltz,write_piano_sheet,play_chord,right_complex)
from analyze import (detect_chords,make_melody)

app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-site.vercel.app"],
    allow_methods=["POST"],
    allow_headers=["*"],
)

ACCOMPANIMENT = {
    "chord": play_chord,
    "chord_octave": octave_chord,
    "octave_arpeggio": octave_arpeggio,
    "rolled_chord": octave_rollout,
    "waltz": waltz,
    "arpeggio": arpeggio,
}


def transcribe(path):
    from basic_pitch.inference import predict
    _, _, events = predict(path)
    notes = [Note(int(p), float(s), float(e - s), int(a * 127), "R")
             for s, e, p, a, *_ in events]
    notes = filter_notes(notes)
    if not notes:
        return [], 0
    tempo, beat_times = track_beats(path)
    notes = quantize(notes, make_time_to_beat(beat_times, tempo))
    notes.sort(key=lambda n: (n.start, n.pitch))
    return assign_hands(notes), tempo


def build_sheet(notes, accompaniment="chord", melody_type="easy", out="piano.musicxml", title = ""):
    chords = detect_chords(notes)
    melody_line = make_melody(notes)

    if melody_type == "hard":
        melody_line = right_complex(melody_line, chords)

    accompaniment_notes = ACCOMPANIMENT[accompaniment](chords)
    write_piano_sheet(melody_line, accompaniment_notes, out, title=title.strip()[:80])

    with open(out, encoding="utf-8") as f:
        return f.read(), melody_line + accompaniment_notes

def straight_sheet(notes, out, title=""):
    def to_dict(n):
        return {"pitch": n.pitch, "start": n.start, "duration": n.length}

    right = [to_dict(n) for n in notes if n.hand == "R"]
    left = [to_dict(n) for n in notes if n.hand == "L"]
    write_piano_sheet(right, left, out, title=title.strip()[:80])

    with open(out, encoding="utf-8") as f:
        return f.read(), right+left


@app.post("/generate")
def generate(
    audio: UploadFile = File(...),
    audioType: str = Form("piano"),
    accompaniment: str = Form("chord"),
    melodyType: str = Form("easy"),
    title: str = Form(""),
):
    if accompaniment not in ACCOMPANIMENT:
        raise HTTPException(400, "Unknown accompaniment")
    if melodyType not in ("easy", "hard"):
        raise HTTPException(400, "Unknown melody type")

    suffix = os.path.splitext(audio.filename or "")[1] or ".wav"
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "input" + suffix)
        with open(path, "wb") as f:
            f.write(audio.file.read())

        notes, tempo = transcribe(path)
        if not notes:
            raise HTTPException(422, "No notes detected")

        out = os.path.join(tmp, "out.musicxml")
        if audioType == "nonPiano":
            musicxml, played = straight_sheet(notes, out, title)
        else:
            musicxml, played = build_sheet(notes, accompaniment, melodyType, out, title)

    return {"musicxml": musicxml, "notes": played, "bpm": tempo if tempo > 0 else 120}