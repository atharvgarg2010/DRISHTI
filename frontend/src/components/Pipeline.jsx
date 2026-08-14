import { motion } from 'framer-motion'

const steps = [
  { num: '01', title: 'Camera Feed', desc: 'Dashcam video ingestion at 30+ FPS.' },
  { num: '02', title: 'AI Detection', desc: 'YOLO11n detects persons, animals, vehicles.' },
  { num: '03', title: 'Object Tracking', desc: 'ByteTrack assigns persistent IDs across frames.' },
  { num: '04', title: 'Trajectory', desc: 'Physics-based vector projection: P(t)=P₀+V·t.' },
  { num: '05', title: 'Risk Engine', desc: 'Multi-factor: speed × visibility × trajectory.' },
  { num: '06', title: 'Driver Action', desc: 'SAFE → SLOW DOWN → BRAKE with explanation.' },
]

const container = { hidden: {}, visible: { transition: { staggerChildren: 0.08 } } }
const child = { hidden: { opacity: 0, y: 25 }, visible: { opacity: 1, y: 0, transition: { duration: 0.4, ease: [0.16, 1, 0.3, 1] } } }

export default function Pipeline() {
  return (
    <section id="pipeline" className="relative py-28 overflow-hidden">
      <div className="absolute inset-0 bg-dark-700/20" />
      <div className="absolute inset-0 bg-grid opacity-20" />

      <div className="relative max-w-6xl mx-auto px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.5 }}
          className="text-center mb-14"
        >
          <span className="text-[11px] font-semibold text-drishti-400/60 uppercase tracking-[0.15em]">How It Works</span>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white mt-3 mb-3">
            Camera Feed to{' '}
            <span className="text-gradient">Driver Action</span>
          </h2>
          <p className="text-sm sm:text-base text-white/25 max-w-xl mx-auto">Six stages transform raw video into explainable safety intelligence.</p>
        </motion.div>

        <motion.div variants={container} initial="hidden" whileInView="visible" viewport={{ once: true, margin: '-50px' }} className="grid md:grid-cols-2 lg:grid-cols-3 gap-3">
          {steps.map((s, i) => (
            <motion.div key={s.num} variants={child} className="group relative rounded-xl p-5 bg-white/[0.015] border border-white/[0.04] hover:border-drishti-500/20 transition-all duration-500">
              <div className="flex items-center gap-3 mb-3">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-drishti-500/20 to-drishti-600/10 text-drishti-300 text-xs font-bold flex items-center justify-center group-hover:from-drishti-500/30 group-hover:to-drishti-600/20 transition-all">
                  {s.num}
                </div>
                <h3 className="text-sm font-semibold text-white/80">{s.title}</h3>
              </div>
              <p className="text-[13px] text-white/30 leading-relaxed pl-11">{s.desc}</p>
              {i < steps.length - 1 && (
                <div className="hidden lg:block absolute -right-1.5 top-1/2 -translate-y-1/2 text-white/10">
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              )}
            </motion.div>
          ))}
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="mt-8 rounded-xl border border-white/[0.04] bg-white/[0.015] p-5"
        >
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div className="flex items-center gap-5">
              <span className="text-[10px] font-semibold text-white/30 uppercase tracking-wider">Decision</span>
              {[
                { label: 'SAFE', color: 'bg-green-500' },
                { label: 'SLOW DOWN', color: 'bg-yellow-500' },
                { label: 'BRAKE', color: 'bg-red-500' },
              ].map(d => (
                <div key={d.label} className="flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full ${d.color}`} />
                  <span className="text-xs text-white/50">{d.label}</span>
                </div>
              ))}
            </div>
            <div className="flex items-center gap-2 text-xs text-white/20">
              <svg className="w-3.5 h-3.5 text-drishti-400/50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Every recommendation includes a natural language reason
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  )
}
