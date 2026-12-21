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
            chord = match_chord(hist, bass_pc)
            results.append(chord)
            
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


if __name__ == "__main__":
    from notes import Note

    # --- helpers -------------------------------------------------------
    def hist_of(*pitches, beats=2):
        """Histogram with `beats` of weight on each pitch's pitch class."""
        h = [0] * 12
        for p in pitches:
            h[p % 12] += beats
        return h

    # --- 1. score_chord ------------------------------------------------
    h = hist_of(60, 64, 67)                                  # C, E, G
    print("C major :", score_chord(h, 0, (0, 4, 7), 0))      # expect 7.5
    print("A minor :", score_chord(h, 9, (0, 3, 7), 0))      # expect 2.8
    print("C dom7  :", score_chord(h, 0, (0, 4, 7, 10), 0))  # expect 6.9

    # --- 2. match_chord ------------------------------------------------
    assert match_chord(hist_of(60, 64, 67), 0) == (0, "maj")     # C E G  -> C major
    assert match_chord(hist_of(55, 59, 62), 7) == (7, "maj")     # G B D  -> G major
    assert match_chord(hist_of(57, 60, 64), 9) == (9, "min")     # A C E  -> A minor
    print("match_chord: OK")

    # --- 3. detect_chords ----------------------------------------------
    # beats 0-2: C E G | beats 2-4: rest | beats 4-8: G B D
    notes = [
        Note(60, 0.0, 2.0, 80), Note(64, 0.0, 2.0, 80), Note(67, 0.0, 2.0, 80),
        Note(55, 4.0, 4.0, 80), Note(59, 4.0, 4.0, 80), Note(62, 4.0, 4.0, 80),
    ]
    result = detect_chords(notes, chord_beats=2)
    print("detect_chords:", result)
    # Stage 1 (raw, one entry per window), expect:
    #   [(0, 'maj'), None, (7, 'maj'), (7, 'maj')]
    # Final version (after fill + merge), expect something like:
    #   [{'start': 0, 'duration': 4, 'name': 'C', ...},
    #    {'start': 4, 'duration': 4, 'name': 'G', ...}]