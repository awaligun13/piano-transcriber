#melody and chord extraction
from notes import load_notes

def load_path(path):
    notes, meta = load_notes(path)
    return notes, meta

def extract_melody(path):

    notes, meta = load_path(path)

    onsets = []#times where notes are played
    for n in notes: #ASSUMES NOTES ARE ALREADY SORTED!!!! ONLY PASS SORTED JSON
        if not onsets or onsets[-1] != n.start:
            onsets.append(n.start)

    picks=[]

    for t in onsets:
        sounding = [n for n in notes if n.start <= t < n.start + n.duration]
        top = max(sounding, key=lambda n: n.pitch)

        if top.start == t:
            picks.append(top)

    melody = []
    for i,n in enumerate(picks):
        duration = n.duration
        if i+1 < len(picks):
            gap = picks[i+1].start - n.start
            duration = min(n.duration, gap)
        melody.append({"pitch": n.pitch, "start": n.start, "duration": duration})

    return melody

def extract_chords(path):
    
    notes, meta = load_path(path)
    