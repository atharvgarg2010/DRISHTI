import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

export default function Loader({ onLoaded }) {
  const [progress, setProgress] = useState(0)
  const [show, setShow] = useState(true)

  useEffect(() => {
    let mounted = true
    const steps = [
      { to: 25, delay: 200 },
      { to: 55, delay: 500 },
      { to: 78, delay: 900 },
      { to: 95, delay: 1300 },
      { to: 100, delay: 1700 },
    ]

    steps.forEach(({ to, delay }) => {
      setTimeout(() => {
        if (mounted) setProgress(to)
      }, delay)
    })

    setTimeout(() => {
      if (mounted) {
        setShow(false)
        setTimeout(() => onLoaded?.(), 600)
      }
    }, 2200)

    return () => { mounted = false }
  }, [onLoaded])

  return (
    <AnimatePresence>
      {show && (
        <motion.div
          initial={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="fixed inset-0 z-[100] bg-dark-800 flex flex-col items-center justify-center"
        >
          <div className="flex flex-col items-center gap-6">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-drishti-500 to-drishti-600 flex items-center justify-center shadow-2xl shadow-drishti-500/20">
              <span className="text-white font-bold text-xl">D</span>
            </div>

            <div className="text-center">
              <h1 className="text-white font-bold text-lg tracking-tight">DRISHTI</h1>
              <p className="text-white/20 text-xs mt-1">Initializing Intelligence Engine</p>
            </div>

            <div className="w-48 relative">
              <div className="h-[2px] bg-white/5 rounded-full overflow-hidden">
                <motion.div
                  className="h-full bg-gradient-to-r from-drishti-500 to-accent-500 rounded-full"
                  style={{ width: `${progress}%` }}
                  transition={{ duration: 0.3, ease: 'easeOut' }}
                />
              </div>
              <div className="flex justify-between mt-2">
                <span className="text-[10px] text-white/15">{progress}%</span>
                <motion.span
                  animate={{ opacity: [0.3, 1, 0.3] }}
                  transition={{ duration: 1.5, repeat: Infinity }}
                  className="text-[10px] text-drishti-400/40"
                >
                  {progress < 100 ? 'Loading modules...' : 'Ready'}
                </motion.span>
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
