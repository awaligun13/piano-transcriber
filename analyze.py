#melody and chord extraction
from notes import load_notes
import math
import numpy as np

NOTES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]

CHORD_TYPES = {
    "maj": (0, 4, 7),
    "min": (0, 3, 7),
    "dom7": (0, 4, 7, 10),
}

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

#detect_chords -> [{"start": 0, "duration": 4, "name": "C", ...}, ...]
def detect_chords(notes, chord_beats = 2):

    windows = []
    for w in range(notes):

    for w in windows:
        chord = match_chord(w)



def score_chord(hist, root, intervals, bass_pc):

    pitch_classes = []
    for i in intervals:#get which note it is. 
        pitch_classes.append((root+i)%12)#this number correlates to index in hist

    total = sum(hist)#total beats of all notes

    inside = 0
    for p in pitch_classes:
        inside+=hist[p]#checks index of sounding notes, adds relevant notes

    outside = total-inside #these beats are soudnig otuside the chords notes

    score = inside - (0.6 * outside)
    if bass_pc == root:
        score += .25*total
    if len(intervals) == 4:
        score -= 0.1*total

    return score

def match_chord(hist, bass_pc):
    best = None
    for root in range(12):
        for (quality, intervals) in CHORD_TYPES.items():
            s = score_chord(hist, root, intervals, bass_pc)
            if best is None or s>best[0]:
                best = (s, root, quality)

    

            
    