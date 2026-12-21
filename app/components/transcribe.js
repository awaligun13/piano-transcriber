import Navbar from "./navbar"

export default function Transcribe(){


  return (
    <main className="min-h-screen flex items-center justify-center bg-white px-6 py-16">
      <div className="flex flex-col md:flex-row items-center gap-12 max-w-5xl w-full">
          <title>Pocket Transcriptor</title>
        <div className = "Settings_Box">
          <div><Navbar/></div>
            <div>
            <h2>Upload Audio Track</h2>
            <input type="file" id = "audio_input" accept="audio/*"/>
            <label className = "switch">
            <input type=  "checkbox"/>
              <span className = "slider"></span>
            </label>
              <div>
               <h3>Transcription Settings</h3>
               <b>Select Piano Audio or Non-Piano Audio</b>
                <div>
                  <h4>Piano Audio</h4> 
                  <label className = "switch">
                    <input type=  "checkbox"/>
                    <span className = "slider"></span>
                  </label>
                  <h4>Non Piano Audio</h4>
                </div>
              </div>
              <div>
                <h3>Arrangement Settings</h3>
              </div>
            </div>
            </div>
          <h1></h1>
      </div>
      <div className = "min-h-screen flex items-center justify-center bg-white px-6 py-16">
    
      </div>
    </main>
  )
}