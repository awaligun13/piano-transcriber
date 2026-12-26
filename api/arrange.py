#accompaniament and melody presets
from music21 import chord, clef, layout, note, stream, metadata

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

def write_piano_sheet(melody, accompaniment, out="piano.musicxml", title = None):
    """Each input: [{"pitch": midi, "start": beats, "duration": beats}, ...]"""
    end = max((snap(n["start"]) + max(snap(n["duration"]), 0.25)
               for n in melody + accompaniment), default=4)

    treble = make_staff(melody, clef.TrebleClef(), end)
    bass = make_staff(accompaniment, clef.BassClef(), end)
    brace = layout.StaffGroup([treble, bass], symbol="brace", barTogether=True)

    score = stream.Score()
    score.metadata = metadata.Metadata()
    score.metadata.title = title or "Untitled"
    for element in (treble, bass, brace):
        score.insert(0, element)
    score.write("musicxml", fp=out)


def chord_at(chords, time):
    for c in chords:
        if c["start"] <= time < (c["start"] + c["duration"]):
            return {(c["root"] + i )% 12 for i in CHORD_TYPES[c["quality"]]}
    return set()

def tones_below(pitch, tones, count):

    found = []

    for p in range(pitch - 3, pitch - 13, -1):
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

        if next_note and length >= 1 and (abs(next_note["start"] - (start+length)) < 0.25):
            low, high = sorted((pitch, next_note["pitch"]))
            between = [p for p in range(low+1, high) if p % 12 in tones]
            if between:
                filler = between[len(between) // 2]
                length -= 0.5
        if start % 2 == 0:
            count = 2
        elif length >= 1:
            count = 1
        else:
            count = 0
        for p in [pitch] + tones_below(pitch, tones, count):
            result.append({"pitch": p, "start": start, "duration": length})

        if filler is not None:
            result.append({"pitch": filler, "start": start + length, "duration": 0.5})

    return result

def play_chord(chords):
    out = []
    for c in chords:
        if c is None: 
            continue
        tones = {(c["root"] + i) % 12 for i in CHORD_TYPES[c["quality"]]}
        bass = 48 + c["root"] 
        upper = [p for p in range(48, 60) if p % 12 in tones and p % 12 != c["root"]]  # C3..B3
        for p in [bass] + upper:
            out.append({"pitch": p, "start": c["start"], "duration": c["duration"]})
    return out

def octave_chord(chords):
    out = []
    for c in chords:
        if c is None: 
            continue
        ints = CHORD_TYPES[c["quality"]]
        tones = {(c["root"] + i) % 12 for i in ints}
        bass = 36 + c["root"] 
        octave = bass + 12
        upper = [p for p in range(48, 60) if p % 12 in tones and p % 12 != c["root"]]
        third = 48 + (c["root"] + ints[1]) % 12

        beats = [
            [bass, octave],        
            [bass] + upper,        
            [third],              
            [bass],  
        ]
        for t in range(int(c["duration"])):
            for p in beats[t % 4]:
                out.append({"pitch": p, "start": c["start"] + t, "duration": 1})
    return out

def octave_arpeggio(chords):
    out = []
    for c in chords:
        if c is None: 
            continue
        ints = CHORD_TYPES[c["quality"]]
        root = c["root"]
        bass = 36 + root
        fifth_low = 36 + (root +ints[2]) % 12
        octave = bass + 12
        third = 48 + (root+ints[1]) % 12
        fifth = 48 + (root + ints[2]) % 12
        top_octave = octave + 12

        roll = [bass, fifth_low, octave, third, fifth, top_octave]

        for bar in range(0, int(c["duration"]), 4):
            length = min(4, c["duration"] - bar)
            start = c["start"] + bar

            for p in (bass, octave):
                out.append({"pitch": p, "start": start, "duration": min(1, length)})

            for k, p in enumerate(roll):
                t = 1 + k * 0.5
                if t >= length:
                    break
                dur = 0.5 if k < len(roll) - 1 else length - t
                out.append({"pitch": p, "start": start + t, "duration": dur})
    return out

def waltz(chords):
    out = []
    for c in chords:
        if c is None: 
            continue
        ints = CHORD_TYPES[c["quality"]]
        bass = 48 + c["root"]                     
        fifth = 48 + (c["root"] + ints[2]) % 12   
        third = 48 + (c["root"] + ints[1]) % 12 
        beats = [
            [fifth],        
            [bass, third],       
            [fifth],              
            [bass, third],  
            ]
        for t in range(int(c["duration"])):
            for p in beats[t % 4]:
                out.append({"pitch": p, "start": c["start"] + t, "duration": 1})
    return out

def octave_rollout(chords):
    out = []
    for c in chords:
        if c is None: 
            continue
        bass = 36 + c["root"]
        octave = 12 + bass
        sixth = bass + 9
    
        beats = [
            [bass],        
            [sixth],        
            [octave],              
            [sixth],  
        ]
        for t in range(int(c["duration"])):
            for p in beats[t % 4]:
                out.append({"pitch": p, "start": c["start"] + t, "duration": 1})
    return out

def arpeggio(chords):
    out = []
    for c in chords:
        if c is None: 
            continue
        ints = CHORD_TYPES[c["quality"]]
        bass = 36 + c["root"]
        sixth = bass + 9
        octave = bass + 12
        sixth_high = octave + 9
        third = octave + ints[1]
        fifth = octave + ints[2]
        top_octave = octave + 12
    
        roll = [bass, sixth, octave, third, fifth, top_octave, sixth_high, fifth]
    
        for bar in range(0, int(c["duration"]), 4):
            length = min(4, c["duration"] - bar)
            start = c["start"] + bar

            for k, p in enumerate(roll):
                t = k * 0.5
                if t >= length:
                    break
                dur = 0.5 if k < len(roll) - 1 else length - t
                out.append({"pitch": p, "start": start + t, "duration": dur})
    return out


