import HomePage from "./components/homePage"
import Navbar from "./components/navbar"

export default function Home() {
  return (
    <main className="min-h-screen w-full bg-white">
      <Navbar />
      <div className = "pt-16">
        <HomePage /> 
      </div>
    </main>
  );
}
