# PocketTranscriber

Upload an audio recording and get piano sheet music back. PocketTranscriber detects the notes in the audio, works out the melody and chords, builds a piano arrangement in the style you choose, and shows the result as sheet music in the browser, where you can play it back and download it.

## Features

- **Audio to sheet music.** Upload a recording (WAV works best) and get a two-staff piano score (treble and bass).
- **Piano or non-piano audio.**
  - *Piano audio* builds an arrangement: a melody line plus a left-hand accompaniment.
  - *Non-piano audio* skips the presets and writes out every note it hears, split between the hands at middle C.
- **Accompaniment styles:** Chord, Chord + Octave, Octave + Arpeggio, Rolled Out Chord, Waltz and Arpeggio.
- **Melody styles:**
  - *Easy* keeps the plain melody line.
  - *Hard* adds chord tones under the melody and short passing notes between melody notes.
- **Custom title** shown at the top of the sheet.
- **In-browser sheet music** rendered with OpenSheetMusicDisplay.
- **Playback** with real piano samples, with Play and Stop buttons.
- **Download** the score as MusicXML and open it in MuseScore or similar programs.

## How it works

```
Browser (Next.js)  ->  /api/generate  ->  Python server (FastAPI)
                                              |
        1. Basic Pitch turns audio into note events
        2. cleanup.py removes ghost notes, finds the tempo and
           snaps notes to a sixteenth-note beat grid
        3. analyze.py picks the melody and detects chords
        4. arrange.py builds the accompaniment and writes MusicXML
                                              |
Browser  <-  { musicxml, notes, bpm }  <-----+
   draws the sheet, plays the notes, offers the download
```

1. **Transcription.** Spotify's [Basic Pitch](https://github.com/spotify/basic-pitch) detects notes (pitch, start, end, volume) in the audio.
2. **Cleanup** (`cleanup.py`). Very short and very quiet notes are dropped, duplicates and overlaps are merged, and `librosa` tracks the beats. Note times are converted from seconds to beats, following tempo changes, and snapped to a sixteenth-note grid.
3. **Analysis** (`analyze.py`).
   - *Melody:* the highest sounding note at each onset.
   - *Chords:* the music is cut into two-beat windows, and each window is scored against major, minor and dominant 7th chords. Matching chords next to each other are merged.
4. **Arrangement** (`arrange.py`). The accompaniment functions turn the chord list into left-hand notes. `right_complex` adds harmony and passing notes to the melody for the Hard setting. `music21` writes both staves as a MusicXML file.
5. **Display and playback.** The frontend draws the MusicXML with OpenSheetMusicDisplay and plays the returned notes with `soundfont-player`.

## Accompaniment styles

| Style | What it plays |
| --- | --- |
| Chord | The whole chord (with a low root), held for the chord's length |
| Chord + Octave | Beat 1: root octave. Beat 2: full chord. Beat 3: the third. Beat 4: the root |
| Octave + Arpeggio | A root octave, then a rolled arpeggio up through the chord |
| Rolled Out Chord | Root, sixth, octave, sixth, one note per beat |
| Waltz | Fifth, then root and third together, repeating |
| Arpeggio | An eight-note rolling pattern from the root up two octaves and back |

## Tech stack

- **Frontend:** Next.js, React, Tailwind CSS, OpenSheetMusicDisplay, soundfont-player
- **Backend:** Python 3.11, FastAPI, Basic Pitch (with ONNX Runtime), librosa, music21, NumPy

## Project structure

```
pocket_transcriptor/
├── api/                    # Python backend
│   ├── server.py           # FastAPI app: the /generate endpoint
│   ├── notes.py            # Note data class and JSON helpers
│   ├── cleanup.py          # filtering, beat tracking, quantizing
│   ├── analyze.py          # melody extraction and chord detection
│   ├── arrange.py          # accompaniment styles and MusicXML writer
│   └── requirements.txt
└── <frontend folder>/      # Next.js app
    └── app/
        ├── page.js                 # home page
        ├── transcribe/page.js      # transcribe page
        ├── api/generate/route.js   # forwards uploads to the Python server
        └── components/             # navbar, homePage, transcribe
```

## Running it locally

You need two terminals, one for each server.

### Requirements

- Python **3.11** (Basic Pitch does not install on newer Python versions)
- Node.js
- `ffmpeg` (only needed for compressed formats like MP3 and M4A; WAV works without it)

### 1. Python server

```bash
cd api
python3.11 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install fastapi uvicorn python-multipart music21 librosa numpy pretty_midi
pip install "setuptools<81" onnxruntime
pip install basic-pitch
uvicorn server:app --port 8000
```

Check that it is running by opening <http://127.0.0.1:8000/docs>.

The first transcription request is slow, because the model loads on first use.

### 2. Website

In the frontend folder, create `.env.local`:

```
PYTHON_API_URL=http://127.0.0.1:8000
```

Then:

```bash
npm install
npm run dev
```

Open <http://localhost:3000>, go to **Transcribe**, upload a short clip (10 to 30 seconds of a single instrument works best), choose your settings and click **Generate Sheet Music**.

Restart `npm run dev` after changing `.env.local`.

## Using the sheet music

- **Play / Stop** plays the generated notes at the detected tempo.
- **Download MusicXML** saves a `.musicxml` file. Open it in [MuseScore](https://musescore.org) to edit, print or export a PDF.

## Known limitations

- **Tempo detection can be off.** Beat trackers often report double or half the real tempo, which makes the sheet look too busy or too sparse.
- **Transcription is imperfect.** Recordings with several instruments, vocals or noise produce extra and missing notes. Clean solo piano works best.
- **Fixed 4/4 time.** The time signature is not detected.
- **Chord vocabulary is small:** major, minor and dominant 7th only.
- **One voice per staff.** A held note is cut off when another note starts later on the same staff.
- **Hand split is simple.** For non-piano audio, notes at or above middle C go to the right hand and the rest to the left.
- **Easy melody** currently returns the plain melody line (a dedicated simplifier has not been written yet).
- **Playback needs an internet connection** the first time, because the instrument sounds are loaded from the web.
- **Local only.** The Python server needs a fair amount of memory for the model, so it has only been run on a local machine.

## Ideas for next steps

- Key signature detection and spelling notes to match the key
- Custom instrument sounds for playback
- An on-screen keyboard that lights up with the music
- A manual BPM field to correct tempo errors

## Credits

- [Basic Pitch](https://github.com/spotify/basic-pitch) by Spotify for note transcription
- [librosa](https://librosa.org) for beat tracking
- [music21](https://web.mit.edu/music21/) for building the score
- [OpenSheetMusicDisplay](https://opensheetmusicdisplay.org) for rendering sheet music
- [soundfont-player](https://github.com/danigb/soundfont-player) for playback sounds
