import { useState } from 'react'
import Navbar from './components/Navbar'
import Hero from './components/Hero'
import Problem from './components/Problem'
import Pipeline from './components/Pipeline'
import Features from './components/Features'
import TechStack from './components/TechStack'
import Waitlist from './components/Waitlist'
import Footer from './components/Footer'
import Loader from './components/Loader'

export default function App() {
  const [loaded, setLoaded] = useState(false)

  return (
    <>
      {!loaded && <Loader onLoaded={() => setLoaded(true)} />}
      <div style={{ opacity: loaded ? 1 : 0, transition: 'opacity 0.6s ease' }}>
        <Navbar />
        <main>
          <Hero />
          <Problem />
          <Pipeline />
          <Features />
          <TechStack />
          <Waitlist />
        </main>
        <Footer />
      </div>
    </>
  )
}
