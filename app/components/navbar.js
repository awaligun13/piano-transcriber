import Link from "next/link";

export default function Navbar(){
    return (
    <nav className="fixed top-0 left-0 w-full h-16 z-50 bg-white border-b border-gray-200 flex items-center px-6 gap-8">
        <Link href = "/" style = {{ fontWeight: "bold", color: "black" }}>PocketTranscriber</Link>

        <div style={{ display: "flex", gap: "20px", alignItems: "center" }}>
            <Link href="/" style={{ color: "black" }}>Home</Link>
            <Link href="/transcribe" style={{ color: "black" }}>Transcribe</Link>
        </div>
    </nav>
    )
}