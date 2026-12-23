#Clean and get rid of implausible notes
#Get tempo and bps
#get time for when each note plays 

#source .venv/bin/activate

#get key
#make midi file


from pathlib import Path

import librosa
import numpy as np
import pretty_midi
from notes import Note, load_notes, save_notes

QUARTER = 0.25
MIN_DURATION = 0.05
MIN_VELOCITY = 20
MIDDLE_C = 60

MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])#Krumhansl-Kessler key profiles for major
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])#and minor keys
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]#array of note names

def filter_notes(notes): #returns cleaned list of notes
    cleaned = []#new array for cleaned notes

    notes = [n for n in notes if n.length >= MIN_DURATION and n.velocity >= MIN_VELOCITY]#get rid of all notes that arent within plausible ranges of velocity and duration
    notes.sort(key=lambda n: (n.pitch, n.start))#sort 

    for n in notes:#iterate, get rid of duplicates and overlap
        if cleaned:
            prev = cleaned[-1]
        else:
            prev = None

        if prev and prev.pitch == n.pitch:#if the last and current note are the same
            if abs(n.start-prev.start) < 0.03:#if two of the same note started within 30 ms
                if n.velocity > prev.velocity:
                    cleaned[-1] = n
                continue
            if n.start < prev.start + prev.length:#overlap
                prev.length = n.start - prev.start#end the previos before the current starts
        cleaned.append(n)

    cleaned.sort(key = lambda n: (n.start,n.pitch))
    return cleaned

def track_beats(audio_path):
    y, sr = librosa.load(audio_path, sr=22050, mono=True)#y is waveform as a numpy array, sr is sample rate
    tempo, beat_times = librosa.beat.beat_track(y=y, sr=sr, units = "time")
    tempo = float(np.atleast_1d(tempo)[0])#save tempo as float array
    return tempo, np.asarray(beat_times)#return tempo and beat times as an array

def make_time_to_beat(beat_times,tempo):#finds pulse of music
    if len(beat_times) < 2:
        return lambda t: t * tempo / 60
    beat_index = np.arange(len(beat_times), dtype=float)
    first_gap = beat_times[1]-beat_times[0]
    last_gap = beat_times[-1]-beat_times[-2]

    def time_to_beat(t):#finds timing of notes in music. allows for tempo fluctuation!
        if t < beat_times[0]:
            return (t-beat_times[0]) / first_gap
        if t > beat_times[-1]:
            return beat_index[-1] + (t - beat_times[-1]) / last_gap
        return float(np.interp(t, beat_times, beat_index))

    return time_to_beat

def quantize(notes, time_to_beat):
    out = []
    for n in notes:
        s = time_to_beat(n.start)
        e = time_to_beat(n.start + n.length)
        qs = round(s / QUARTER) * QUARTER
        qe = round(e / QUARTER) * QUARTER
        if qe <= qs:
            qe = qs + QUARTER
        out.append(Note(n.pitch, qs, qe - qs, n.velocity, n.hand))
    # shift so the piece starts at beat 0 (also drops pickup-note negatives)
    offset = min(n.start for n in out)
    for n in out:
        n.start -= offset
    return out


def assign_hands(notes):
    for n in notes:
        n.hand = "R" if n.pitch >= MIDDLE_C else "L"
    return notes


def detect_key(notes):
    hist = np.zeros(12)
    for n in notes:
        hist[n.pitch % 12] += n.length
    best = (-2.0, None)
    for tonic in range(12):
        for profile, mode in ((MAJOR, "major"), (MINOR, "minor")):
            corr = np.corrcoef(hist, np.roll(profile, tonic))[0, 1]
            if corr > best[0]:
                best = (corr, f"{NAMES[tonic]} {mode}")
    return best[1], float(best[0])


def write_check_midi(notes, bpm, path):
    pm = pretty_midi.PrettyMIDI(initial_tempo=bpm)
    inst = pretty_midi.Instrument(program=0)
    spb = 60.0 / bpm
    for n in notes:
        inst.notes.append(pretty_midi.Note(
            velocity=n.velocity, pitch=n.pitch,
            start=n.start * spb, end=(n.start + n.length) * spb))
    pm.instruments.append(inst)
    pm.write(str(path))


def cleanup(raw_json, out_dir="output"):
    notes, meta = load_notes(raw_json)
    n_raw = len(notes)

    notes = filter_notes(notes)
    print(f"Filtered {n_raw} -> {len(notes)} notes")

    tempo, beat_times = track_beats(meta["audio"])
    print(f"Estimated tempo: {tempo:.1f} BPM, {len(beat_times)} beats tracked")

    notes = quantize(notes, make_time_to_beat(beat_times, tempo))
    notes = assign_hands(notes)
    key, confidence = detect_key(notes)
    print(f"Estimated key: {key} (correlation {confidence:.2f})")

    stem = Path(raw_json).name.replace(".raw.json", "")
    out = Path(out_dir)
    save_notes(notes, out / f"{stem}.clean.json",
               meta={"tempo": tempo, "key": key, "time_signature": "4/4", "grid": QUARTER})
    write_check_midi(notes, tempo, out / f"{stem}.clean.mid")
    print(f"Wrote {out / (stem + '.clean.json')} and {out / (stem + '.clean.mid')}")

