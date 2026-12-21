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
        sounding = [n for n in notes if n.start <= t < (n.start + n.length)]
        top = max(sounding, key=lambda n: n.pitch)

        if top.start == t:
            picks.append(top)

    melody = []
    for i,n in enumerate(picks):
        duration = n.length
        if i+1 < len(picks):
            gap = picks[i+1].start - n.start
            duration = min(n.length, gap)
        melody.append({"pitch": n.pitch, "start": n.start, "duration": duration})

    return melody

#detect_chords -> [{"start": 0, "duration": 4, "name": "C", ...}, ...]
def detect_chords(notes, chord_beats = 2):

    total_beats = 0;
    for note in notes:
        total_beats = max(total_beats, note.start + note.length)
        
    window_num = math.ceil(total_beats/chord_beats)

    results = []


    for num in range(window_num):
        window_start = num * chord_beats
        window_end = window_start + chord_beats

        hist = [0] * 12
        lowest = None

        for n in notes:
            overlap = min(n.start + n.length, window_end) - max(n.start, window_start)
            if not overlap <= 0: 
                hist[n.pitch%12]+=overlap
                if overlap >= 0.5 and (lowest is None or n.pitch < lowest):
                    lowest = n.pitch

        if sum(hist) == 0:
            results.append(None)
        else:
            bass_pc = None if lowest == None else (lowest%12)
            root, quality = match_chord(hist, bass_pc)
            name = NOTES[root] 

            prev  = results[-1] if results else None
            if prev and prev["name"] == name and prev["start"] + prev["duration"] == window_start:
                prev["duration"] += chord_beats
            else:
                results.append({
                    "start": window_start,
                    "duration": chord_beats,
                    "name": name,
                    "root": root,
                    "quality": quality,
                    })
    return results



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
    return best[1], best[2]
