

export default function HomePage() {
    return(
        <main className="min-h-screen flex items-center justify-center bg-purple-50 px-6 py-16 text-purple-900">
            <div className="flex flex-col md:flex-row items-center gap-12 max-w-5xl w-full">
                <div className="flex-1 space-y-6">
                    <h1 className="text-4xl font-bold tracking-tight text-gray-900">
                        PocketTranscriber
                    </h1>
                    <p className="text-lg text-gray-600 leading-relaxed">
                        PocketTranscriber turns any audio recording into playable piano sheet music. Upload a 
                        song, choose whether it's piano or another instrument, and it picks out the melody and 
                        chords for you. Then pick an arrangement style and difficulty, from a simple melody to 
                        fuller harmonies with a left-hand accompaniment, and see the finished score right in your
                         browser.
                    </p>
                </div>
                <div className="flex-1 w-full rounded-2xl overflow-hidden shadow-md bg-gray-100 flex items-center justify-center h-120">
                    <img
                        src="/Designer-11.png"
                        alt="Audio to music pipeline"
                        className="w-full h-full object-cover"
                    />
                </div>
            </div>
        </main>
    )
}