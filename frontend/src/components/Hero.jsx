import { useRef } from 'react'
import { motion, useScroll, useTransform } from 'framer-motion'
import ThreeScene from './ThreeScene'

function RiskBadge() {
  return (
    <motion.div
      initial={{ opacity: 0, x: 30 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.6, delay: 0.5 }}
      className="absolute -right-4 top-12 w-48"
    >
      <div className="glass rounded-xl p-3.5">
        <div className="flex items-center justify-between mb-2">
          <span className="text-[10px] font-semibold text-white/40 uppercase tracking-widest">Risk</span>
          <motion.span
            animate={{ opacity: [0.6, 1, 0.6] }}
            transition={{ duration: 2, repeat: Infinity }}
            className="text-lg font-bold text-red-400"
          >87%</motion.span>
        </div>
        <div className="h-1 rounded-full bg-white/5 overflow-hidden mb-2.5">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: '87%' }}
            transition={{ duration: 1.2, delay: 0.8, ease: [0.16, 1, 0.3, 1] }}
            className="h-full rounded-full bg-gradient-to-r from-green-500 via-yellow-500 to-red-500"
          />
        </div>
        <div className="flex items-center gap-1.5 text-[10px] text-white/30">
          <span className="w-1.5 h-1.5 rounded-full bg-yellow-400 animate-pulse" />
          Action: SLOW DOWN
        </div>
      </div>
    </motion.div>
  )
}

function ReasoningCard() {
  return (
    <motion.div
      initial={{ opacity: 0, x: 30 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.6, delay: 0.7 }}
      className="absolute -left-8 bottom-8 w-56"
    >
      <div className="glass rounded-xl p-3">
        <div className="flex items-start gap-2">
          <svg className="w-3.5 h-3.5 text-drishti-400 mt-0.5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <p className="text-[11px] text-drishti-300/80 leading-relaxed">
            "Dog predicted to enter vehicle lane in 1.8s. Visibility is low."
          </p>
        </div>
      </div>
    </motion.div>
  )
}

export default function Hero() {
  const ref = useRef(null)
  const { scrollYProgress } = useScroll({ target: ref, offset: ['start start', 'end start'] })
  const opacity = useTransform(scrollYProgress, [0, 0.8], [1, 0])
  const y = useTransform(scrollYProgress, [0, 0.8], [0, 60])

  return (
    <section ref={ref} className="relative min-h-screen flex items-center overflow-hidden bg-dark-800">
      <div className="absolute inset-0 bg-gradient-to-b from-drishti-500/[0.03] via-transparent to-dark-800" />
      <div className="absolute inset-0 bg-grid opacity-30" />
      <ThreeScene />

      <div className="absolute inset-0 bg-gradient-to-r from-dark-800/60 via-transparent to-dark-800/30 pointer-events-none" />
      <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-dark-800 to-transparent pointer-events-none" />

      <motion.div style={{ opacity, y }} className="relative z-10 w-full">
        <div className="max-w-7xl mx-auto px-6 lg:px-8 py-32 lg:py-40">
          <div className="max-w-2xl">
            <motion.div
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-drishti-500/10 border border-drishti-500/15 mb-6"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-drishti-400 animate-pulse" />
              <span className="text-[11px] font-medium text-drishti-300/80 uppercase tracking-wider">AI Road Intelligence</span>
            </motion.div>

            <motion.h1
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.05 }}
              className="text-5xl sm:text-6xl lg:text-7xl font-extrabold text-white leading-[0.95] tracking-[-0.03em]"
            >
              Your Intelligent
              <br />
              <span className="text-gradient">Co-Pilot</span>
              <br />
              <span className="text-white/40">for Indian Roads</span>
            </motion.h1>

            <motion.p
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.1 }}
              className="text-[15px] sm:text-base text-white/30 leading-relaxed mt-5 max-w-lg"
            >
              DRISHTI predicts trajectory, evaluates risk, and delivers explainable driving recommendations — purpose-built for India's dynamic roads.
            </motion.p>

            <motion.div
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.15 }}
              className="flex flex-wrap gap-3 mt-8"
            >
              <a href="#pipeline" className="group relative px-6 py-2.5 rounded-full overflow-hidden">
                <span className="absolute inset-0 bg-gradient-to-r from-drishti-600 to-drishti-500 transition-transform duration-300 group-hover:scale-105" />
                <span className="relative text-white text-sm font-semibold flex items-center gap-2">
                  See How It Works
                  <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
                  </svg>
                </span>
              </a>
              <a href="#features" className="px-6 py-2.5 rounded-full text-sm font-medium text-white/50 border border-white/[0.06] hover:bg-white/[0.03] hover:text-drishti-300 hover:border-drishti-500/20 transition-all duration-300">
                Features
              </a>
            </motion.div>

            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.6, delay: 0.3 }}
              className="mt-14 flex items-center gap-10"
            >
              {[
                { value: '<30ms', label: 'Latency' },
                { value: '99.7%', label: 'Accuracy' },
                { value: '24/7', label: 'Monitoring' },
              ].map(s => (
                <div key={s.label}>
                  <div className="text-lg sm:text-xl font-bold text-white/90">{s.value}</div>
                  <div className="text-[11px] text-white/20 mt-0.5">{s.label}</div>
                </div>
              ))}
            </motion.div>
          </div>
        </div>
      </motion.div>

      <div className="hidden lg:block absolute right-[10%] top-1/2 -translate-y-1/2 w-80">
        <RiskBadge />
        <ReasoningCard />
      </div>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1 }}
        className="absolute bottom-6 left-1/2 -translate-x-1/2"
      >
        <motion.div animate={{ y: [0, 6, 0] }} transition={{ duration: 2, repeat: Infinity }} className="w-5 h-8 rounded-full border border-white/10 flex items-start justify-center pt-1.5">
          <div className="w-1 h-2 rounded-full bg-white/30" />
        </motion.div>
      </motion.div>
    </section>
  )
}
