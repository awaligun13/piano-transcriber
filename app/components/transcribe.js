import Navbar from "./navbar"

export default function Transcribe(){

  return (
    <main className="min-h-screen flex flex-col md:flex-row bg-white">

      <section className="w-full md:w-1/2 min-h-screen overflow-y-auto p-8 border-b md:border-b-0 md:border-r border-gray-200">
        <Navbar />

        <h2 className="mt-8 text-xl font-semibold">Upload Audio Track</h2>
        <input type="file" id="audio_input" accept="audio/*" className="mt-3" />

        <div className="mt-8">
          <h3 className="text-lg font-semibold">Transcription Settings</h3>
          <b>Select Piano Audio or Non-Piano Audio</b>
          <div className="mt-3 flex items-center gap-3">
            <h4>Piano Audio</h4>
            <label className="switch">
              <input type="checkbox" />
              <span className="slider"></span>
            </label>
            <h4>Non Piano Audio</h4>
          </div>
        </div>

        <div className="mt-8">
          <h3 className="text-lg font-semibold">Arrangement Settings</h3>
        </div>
      </section>

      <section className="w-full md:w-1/2 min-h-screen p-8 bg-gray-50">
        <div id="sheet_music" className="h-full w-full overflow-auto">
          {/* render the sheet music here */}
        </div>
      </section>
    </main>
  );
}