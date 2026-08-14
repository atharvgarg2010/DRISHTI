import { motion } from 'framer-motion'

const features = [
  {
    title: 'Real-Time Detection',
    desc: 'YOLO11n identifies pedestrians, animals, and vehicles at 30+ FPS.',
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />,
  },
  {
    title: 'Multi-Object Tracking',
    desc: 'ByteTrack assigns persistent IDs for accurate velocity and trajectory per entity.',
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z" />,
  },
  {
    title: 'Risk Intelligence',
    desc: 'Multi-factor formula: severity × trajectory × visibility × speed. India-tuned with livestock safety override.',
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />,
    wide: true,
  },
  {
    title: 'Physics Trajectory',
    desc: 'Kinematic vector projection P(t)=P₀+V·t forecasts future object positions with deterministic precision.',
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13 10V3L4 14h7v7l9-11h-7z" />,
    wide: true,
  },
  {
    title: 'Explainable AI',
    desc: 'No black boxes. Every warning comes with plain-English reasoning you can understand.',
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />,
  },
  {
    title: 'Real-Time WebSocket',
    desc: 'FastAPI WebSocket streams detection data & risk metrics live to the dashboard.',
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8.111 16.404a5.5 5.5 0 017.778 0M12 20h.01m-7.08-7.071c3.904-3.905 10.236-3.905 14.141 0M1.394 9.393c5.857-5.858 15.355-5.858 21.213 0" />,
  },
]

const container = { hidden: {}, visible: { transition: { staggerChildren: 0.06 } } }
const child = { hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0, transition: { duration: 0.4, ease: [0.16, 1, 0.3, 1] } } }

export default function Features() {
  return (
    <section id="features" className="relative py-28 overflow-hidden">
      <div className="absolute inset-0 bg-gradient-radial opacity-40" />

      <div className="relative max-w-6xl mx-auto px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.5 }}
          className="text-center mb-14"
        >
          <span className="text-[11px] font-semibold text-drishti-400/60 uppercase tracking-[0.15em]">Capabilities</span>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white mt-3 mb-3">
            Beyond{' '}
            <span className="text-gradient">Detection</span>
          </h2>
          <p className="text-sm sm:text-base text-white/25 max-w-xl mx-auto">Vision, prediction, and reasoning in one real-time co-pilot.</p>
        </motion.div>

        <motion.div variants={container} initial="hidden" whileInView="visible" viewport={{ once: true, margin: '-50px' }} className="grid md:grid-cols-2 lg:grid-cols-3 gap-3">
          {features.map((f, i) => (
            <motion.div
              key={f.title}
              variants={child}
              className={`group relative rounded-xl p-6 bg-white/[0.015] border border-white/[0.04] hover:border-drishti-500/20 hover:bg-white/[0.025] transition-all duration-500 ${f.wide ? 'lg:col-span-2' : ''}`}
            >
              <div className="w-9 h-9 rounded-lg bg-drishti-500/10 text-drishti-400 flex items-center justify-center mb-4 group-hover:bg-drishti-500/20 group-hover:scale-105 transition-all duration-300">
                <svg className="w-[18px] h-[18px]" fill="none" stroke="currentColor" viewBox="0 0 24 24">{f.icon}</svg>
              </div>
              <h3 className="text-sm font-semibold text-white/80 mb-1.5">{f.title}</h3>
              <p className="text-[13px] text-white/30 leading-relaxed">{f.desc}</p>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </section>
  )
}
