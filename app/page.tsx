

export default function Home() {
  return (
    <div>
      <title>Pocket Transcriptor</title>
      <div className = "Settings_Box">
        <h1>Transcription Settings</h1>
        <div>
          <h2>Upload Audio Track</h2>
          <input type="file" id = "audio_input" accept="audio/*"/>
          <label className = "switch">
            <input type=  "checkbox"/>
            <span className = "slider"></span>
          </label>

        </div>
      </div>
      <h1></h1>
    </div>
  );
}
