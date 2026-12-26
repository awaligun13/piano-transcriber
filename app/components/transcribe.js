"use client"
import {useState, useRef, useEffect} from "react";

export default function Transcribe(){

  const sheetRef = useRef(null)
  const osmdRef = useRef(null)

  const[fileName, setFileName] = useState("No File Selected")
  const[file, setFile] = useState(null)
  const[audioType, setAudioType] = useState("piano")
  const isPiano = audioType === "piano"
  const[melodyType, setMelodyType] = useState(null)
  const [title, setSheetTitle] = useState("");

  const [accompaniment, setAccompaniment] = useState(null)

  const accompanimentOptions = [
  { value: "chord", label: "Chord" },
  { value: "chord_octave", label: "Chord + Octave" },
  { value: "octave_arpeggio", label: "Octave + Arpeggio" },
  { value: "rolled_chord", label: "Rolled Out Chord" },
  { value: "waltz", label: "Waltz" },
  { value: "arpeggio", label: "Arpeggio" },
  ];

  const canGenerate = file != null && (!isPiano || (accompaniment != null && melodyType != null))

  const[loading, setLoading] = useState(false)
  const[error, setError] = useState(null)
  const[musicxml, setMusicxml] = useState(null)

  const [playback, setPlayback] = useState(null);
  const [playing, setPlaying] = useState(false);

  const ctxRef = useRef(null);
  const instrumentRef = useRef(null);
  const timerRef = useRef(null);

  useEffect(() => {
  if (!musicxml || !sheetRef.current) return;
  let cancelled = false;

  async function draw() {
    const { OpenSheetMusicDisplay } = await import("opensheetmusicdisplay");
    if (cancelled) return;

    if (!osmdRef.current) {
      osmdRef.current = new OpenSheetMusicDisplay(sheetRef.current, {
        autoResize: true,
        drawTitle: true,
        drawingParameters: "compacttight",
      });
    }
    osmdRef.current.zoom = 0.6;
    await osmdRef.current.load(musicxml);
    osmdRef.current.render();
  }

  draw();
  return () => {
    cancelled = true;
  };
  }, [musicxml]);


  async function handleGenerate(){
    if (!canGenerate)
      return;
    setLoading(true)
    setError(null)

    const form = new FormData()
    form.append("audio", file)
    form.append("audioType", audioType)
    if (isPiano){
      form.append("accompaniment", accompaniment)
      form.append("melodyType", melodyType)
    }
    form.append("title", title)
    try{
      const res = await fetch("/api/generate", { method: "POST", body: form });
      const data = await res.json();
      setMusicxml(data.musicxml);
      setSheetTitle(title);
      setPlayback(data.notes ? { notes: data.notes, bpm: data.bpm ?? 120 } : null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
      }

  async function getInstrument() {
    if (instrumentRef.current) return instrumentRef.current;
      const mod = await import("soundfont-player");
      const Soundfont = mod.default ?? mod;
    if (!ctxRef.current) ctxRef.current = new AudioContext();
    instrumentRef.current = await Soundfont.instrument(
    ctxRef.current,
    "acoustic_grand_piano"
    );
    return instrumentRef.current;
  }

    async function handlePlay(){
      if (!playback)
        return
      const instrument = await getInstrument()
      const ctx = ctxRef.current
      await ctx.resume()

      instrument.stop()
      clearTimeout(timerRef.current)

      const startAt = ctx.currentTime + 0.1;
      const secPerBeat = 60 / playback.bpm;
      let end = 0;
      for (const n of playback.notes) {
        const start = n.start * secPerBeat;
        const dur = n.duration * secPerBeat;
        end = Math.max(end, start + dur);
        instrument.play(n.pitch, startAt + start, { duration: dur });
      }

      setPlaying(true);
      timerRef.current = setTimeout(() => setPlaying(false), (end + 1.5) * 1000);
    }
    async function handleStop(){
      instrumentRef.current?.stop();
      clearTimeout(timerRef.current);
      setPlaying(false);
    }

    function saveFile(info, filename){
      const url = URL.createObjectURL(info)
      const a = document.createElement("a")
      a.href = url
      a.download = filename
      a.click()
      URL.revokeObjectURL(url)
    }
    function fileBase(){
    const cleaned = title.replace(/[^\w\- ]+/g, "").trim().replace(/\s+/g, "-");
    return cleaned || "sheet-music";
    }
    function downloadMusicXml() {
      saveFile(new Blob([musicxml], { type: "application/xml" }), `${fileBase()}.musicxml`);   
    }
    
  return (
  <div className="flex flex-col md:flex-row w-full md:h-[calc(100vh-4rem)] bg-purple-50 text-purple-900">

    <section className="w-full md:w-1/2 md:h-full overflow-y-auto p-8 flex flex-col items-center text-center border-b md:border-b-0 md:border-r border-purple-200">

      <h2 className="mt-8 text-xl font-semibold">Upload Audio Track</h2>
      <div className="mt-3 flex flex-col items-center gap-2">
      <label
        htmlFor="audio_input"
        className="cursor-pointer rounded-lg border border-purple-300 bg-white px-4 py-2 text-sm font-medium text-purple-900 hover:bg-purple-100"
      >
        Choose File
      </label>
      <input
        type="file"
        id="audio_input"
        accept="audio/*"
        className="hidden"
        onChange={(e) =>{
        const selected = e.target.files[0] ?? null;
        setFileName(selected?.name ?? "No file selected")
        setFile(selected)
        }
        }
      />
      <span className="text-sm">{fileName}</span>
      <label className="mt-8 flex flex-col items-center gap-2">
        <span className="font-semibold">Name to be displayed at top of music</span>
        <input
          type="text"
          value={title}
          onChange={(e) => setSheetTitle(e.target.value)}
          maxLength={80}
          placeholder="My Song"
          className="w-64 rounded-lg border border-purple-300 bg-white px-3 py-2 text-center"
        />
      </label>
    </div>

      <div className="flex flex-col items-center gap-3 mt-8">
        <h3 className="text-lg font-semibold">Transcription Settings</h3>
        <b>Select Piano Audio or Non-Piano Audio</b>

        <div className="flex items-center justify-center gap-6">
          <label className="flex items-center gap-2">
            <input 
            type="radio" 
            name="audioType" 
            value="piano" 
            checked={isPiano}
            onChange={() => setAudioType("piano")} />
            Piano Audio
          </label>
          <label className="flex items-center gap-2">
            <input 
            type="radio" 
            name="audioType" 
            value="nonpiano" 
            checked = {!isPiano}
            onChange={() => setAudioType("nonpiano")}/>
            Non Piano Audio
          </label>
        </div>
      
        <fieldset
          disabled={!isPiano}
          className={`mt-8 flex flex-col items-center gap-3 ${isPiano ? "" : "opacity-40"}`}
          >
          <h3 className="text-lg font-semibold">Arrangement Settings</h3>

          <div className="grid grid-cols-2 divide-x divide-purple-200 rounded-lg border border-purple-200 bg-white">
            <div className="flex flex-col gap-2 p-4">
              <h4 className="font-semibold">Accompaniment</h4>
                {accompanimentOptions.map((opt) => (
              <label key={opt.value} className="flex items-center gap-2">
              <input
              type="radio"
              name="accompaniment"
              value={opt.value}
              checked={accompaniment === opt.value}
              onChange={() => setAccompaniment(opt.value)}
              />{opt.label}
              </label>))}
            </div>

            <div className="flex flex-col gap-2 p-4">
              <h4 className="font-semibold">Melody</h4>
              <label className="flex items-center gap-2">
                <input
                  type="radio"
                  name="melodyType"
                  value="easy"
                  checked={melodyType === "easy"}
                  onChange={() => setMelodyType("easy")}
                />
                Easy
              </label>
              <label className="flex items-center gap-2">
                <input
                  type="radio"
                  name="melodyType"
                  value="hard"
                  checked={melodyType === "hard"}
                  onChange={() => setMelodyType("hard")}
                />
                Hard
              </label>
            </div>
          </div>
        </fieldset>
         <div>
              <button
                type="button"
                disabled={!canGenerate || loading}
                onClick={handleGenerate}
                className="mt-8 rounded-lg bg-purple-700 px-6 py-3 font-semibold text-white hover:bg-purple-800 disabled:cursor-not-allowed disabled:opacity-40 disabled:hover:bg-purple-700"
              >
                {loading ? "Generating..." : "Generate Sheet Music"}
              </button>
              {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
          </div>
      </div>
    </section>

    <section className="w-full md:w-1/2 md:h-full overflow-auto p-8 flex flex-col items-center">
      {playback && (
        <div className="mb-4 flex gap-3">
        <button
        type="button"
        onClick={handlePlay}
        disabled={playing}
        className="rounded-lg bg-purple-700 px-6 py-2 font-semibold text-white hover:bg-purple-800 disabled:cursor-not-allowed disabled:opacity-40"
      >
        Play
      </button>
      <button
        type="button"
        onClick={handleStop}
        disabled={!playing}
        className="rounded-lg border border-purple-300 bg-white px-6 py-2 font-semibold text-purple-900 hover:bg-purple-100 disabled:cursor-not-allowed disabled:opacity-40"
      >
        Stop
      </button>
      <div className="mb-4 flex gap-3">
        <button
        type="button"
        onClick={downloadMusicXml}
        className="rounded-lg border border-purple-300 bg-white px-4 py-2 text-sm font-semibold text-purple-900 hover:bg-purple-100"
        >
       Download MusicXML
      </button>
      </div>
      </div>
      )}
      <div id="sheet_music" ref={sheetRef} className="w-full flex-1 min-h-0 overflow-auto bg-white rounded-lg shadow p-4" />
    </section>
  </div>
  )
}