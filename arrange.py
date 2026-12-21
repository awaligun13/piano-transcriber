#accompaniament and melody presets
from music21 import chord, clef, layout, note, stream

CHORD_TYPES = {
    "maj": (0, 4, 7),
    "min": (0, 3, 7),
    "dom7": (0, 4, 7, 10),
}

def snap(x):
    return round(x*4)/4

def make_staff(notes, staff_clef, end):
    groups = {}
    for n in notes:
        groups.setdefault(snap(n["start"]), []).append(n)#snaps notes to 16th note, search for in dict, if in, add to, else, create new entry for time

    staff = stream.PartStaff()
    staff.insert(0, staff_clef)#create staff starting at beat 0
    starts = sorted(groups)#sort groups within sorted into chronilogical order
    for i, start in enumerate(starts):
        group = groups[start]#get group of notes at this beat
        length = max(max(snap(n["duration"]) for n in group), 0.25)#find longest lasting note within group
        if i+1 < len(starts):#check for overlap if this isnt the last notes
            length = min(length, starts[i+1] - start)
        pitches = sorted({n["pitch"] for n in group})
        if len(pitches) == 1:
            element = note.Note(pitches[0], quarterLength= length)
        else:
            element = chord.Chord(pitches, quarterLength = length)
        staff.insert(start, element)
    staff.makeRests(refStreamOrTimeRange=[0,end], fillGaps = True, inPlace = True)
    return staff

#def make_sheet(melody, accompaniment, out = "piano.musicxml"):#will take in notes and chords, create melody based on complexity, accompianiament based on difficulty


def chord_at(chords, time):
    for c in chords:
        if c["start"] <= time < (c["start"] + c["duration"]):
            return {(c["root"] + 1 )% 12 for i in CHORD_TYPES[c["quality"]]}
    return set()

def tones_below(pitch, tones, count):

    found = []

    for p in range(pitch - 3, pitch - 12, -1):
        if len(found) == count:
            break

        if p % 12 in tones and (not found or found[-1] -p >= 3):
            found.append(p)

    return found

def right_complex(notes, chords):
    result = []
    notes = sorted(notes, key = lambda n: n["start"])

    for i, n in enumerate(notes):
        start, length, pitch = n["start"], n["duration"], n["pitch"]
        tones = chord_at(chords, start)
        if (i+1 < len(notes)):
            next_note = notes[i+1]
        else:
            next_note = None
        filler = None

def arpeggio(chord):

def low_octave(chord):




def left_easy(chords):

def left_medium(chords):

def left_hard(chords):

