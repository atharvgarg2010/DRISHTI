import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const links = [
  { label: 'Problem', href: '#problem' },
  { label: 'Pipeline', href: '#pipeline' },
  { label: 'Features', href: '#features' },
  { label: 'Tech', href: '#tech' },
]

export default function Navbar() {
  const [open, setOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 60)
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <motion.nav
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
      className="fixed top-0 left-0 right-0 z-50 px-4 pt-4"
    >
      <div className={`max-w-6xl mx-auto rounded-2xl transition-all duration-500 ${
        scrolled ? 'bg-dark-700/80 backdrop-blur-2xl border border-white/[0.04] shadow-2xl shadow-drishti-500/[0.02]' : 'bg-transparent'
      }`}>
        <div className="flex items-center justify-between h-14 px-5">
          <a href="#" className="flex items-center gap-2.5 group">
            <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-drishti-400 to-drishti-600 flex items-center justify-center shadow-lg shadow-drishti-500/20 group-hover:shadow-drishti-500/40 transition-all duration-300">
              <span className="text-white font-bold text-[10px] tracking-tight">D</span>
            </div>
            <span className="font-bold text-base text-white/90 tracking-tight">DRISHTI</span>
          </a>

          <div className="hidden md:flex items-center gap-7">
            {links.map(l => (
              <a key={l.label} href={l.href} className="text-[13px] font-medium text-white/40 hover:text-drishti-400 transition-all duration-300 relative group">
                {l.label}
                <span className="absolute -bottom-0.5 left-0 w-0 h-[1.5px] bg-drishti-400/60 transition-all duration-300 group-hover:w-full" />
              </a>
            ))}
            <a href="#pipeline" className="text-[13px] font-semibold px-4 py-1.5 rounded-full bg-white/[0.04] hover:bg-drishti-500/20 text-white/70 hover:text-drishti-300 border border-white/[0.06] hover:border-drishti-500/30 transition-all duration-300">
              View Demo
            </a>
          </div>

          <button className="md:hidden p-1.5 text-white/40 hover:text-white/80" onClick={() => setOpen(!open)}>
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              {open ? <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M6 18L18 6M6 6l12 12" />
                : <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 6h16M4 12h16M4 18h16" />}
            </svg>
          </button>
        </div>

        <AnimatePresence>
          {open && (
            <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }} exit={{ opacity: 0, height: 0 }} className="md:hidden overflow-hidden border-t border-white/[0.04]">
              <div className="flex flex-col p-3 gap-0.5">
                {links.map(l => (
                  <a key={l.label} href={l.href} onClick={() => setOpen(false)}
                    className="text-sm font-medium text-white/40 hover:text-drishti-400 py-2 px-3 rounded-lg hover:bg-white/[0.03] transition-all">
                    {l.label}
                  </a>
                ))}
                <a href="#pipeline" onClick={() => setOpen(false)}
                  className="text-sm font-semibold text-drishti-300 bg-drishti-500/10 py-2 px-3 rounded-lg text-center mt-1">
                  View Demo
                </a>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.nav>
  )
}
