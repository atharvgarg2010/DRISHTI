import { motion } from 'framer-motion'

const items = [
  {
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 11c0 3.517-1.009 6.799-2.753 9.571m-3.44-2.04l.054-.09A13.916 13.916 0 008 11a4 4 0 118 0c0 1.017-.07 2.019-.203 3m-2.118 6.844A21.88 21.88 0 0015.171 17m3.839 1.132c.645-2.266.99-4.659.99-7.132A8 8 0 008 4.07M3 15.364c.64-1.319 1-2.8 1-4.364 0-1.457.39-2.823 1.07-4" />,
    title: 'Unpredictable Animals',
    desc: 'Stray cattle and dogs crossing highways — standard ADAS trained on Western roads can\'t anticipate this.',
  },
  {
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13 10V3L4 14h7v7l9-11h-7z" />,
    title: 'Poor Visibility',
    desc: 'Fog, smog, monsoon rains, and unlit roads severely limit driver reaction time at high speeds.',
  },
  {
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.368 2.684 3 3 0 00-5.368-2.684z" />,
    title: 'Mixed Traffic',
    desc: 'Rickshaws, bicycles, trucks, and pedestrians sharing the same lane — detection alone is not enough.',
  },
]

const container = { hidden: {}, visible: { transition: { staggerChildren: 0.12 } } }
const child = { hidden: { opacity: 0, y: 30 }, visible: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.16, 1, 0.3, 1] } } }

export default function Problem() {
  return (
    <section id="problem" className="relative py-28 overflow-hidden">
      <div className="absolute inset-0 bg-dark-700/30" />
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[800px] bg-drishti-500/[0.02] rounded-full blur-3xl pointer-events-none" />

      <div className="relative max-w-6xl mx-auto px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.5 }}
          className="text-center mb-14"
        >
          <span className="text-[11px] font-semibold text-drishti-400/60 uppercase tracking-[0.15em]">The Challenge</span>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white mt-3 mb-3">
            Indian Roads Are{' '}
            <span className="text-gradient">Different</span>
          </h2>
          <p className="text-sm sm:text-base text-white/25 max-w-xl mx-auto">
            Standard driver assistance fails in India's heterogeneous, unpredictable traffic.
          </p>
        </motion.div>

        <motion.div variants={container} initial="hidden" whileInView="visible" viewport={{ once: true, margin: '-50px' }} className="grid md:grid-cols-3 gap-4">
          {items.map(i => (
            <motion.div key={i.title} variants={child} className="group relative rounded-xl p-6 bg-white/[0.02] border border-white/[0.04] hover:bg-white/[0.03] hover:border-drishti-500/20 transition-all duration-500">
              <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-drishti-500/[0.02] to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
              <div className="w-9 h-9 rounded-lg bg-drishti-500/10 text-drishti-400 flex items-center justify-center mb-4 group-hover:bg-drishti-500/20 group-hover:scale-105 transition-all duration-300">
                <svg className="w-[18px] h-[18px]" fill="none" stroke="currentColor" viewBox="0 0 24 24">{i.icon}</svg>
              </div>
              <h3 className="text-base font-semibold text-white/90 mb-2">{i.title}</h3>
              <p className="text-sm text-white/30 leading-relaxed">{i.desc}</p>
            </motion.div>
          ))}
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="mt-10 rounded-xl border border-white/[0.04] bg-white/[0.015] p-6 sm:p-8 text-center"
        >
          <span className="text-[11px] font-semibold text-drishti-400/60 uppercase tracking-[0.15em]">The Core Problem</span>
          <p className="text-base sm:text-lg text-white/70 font-medium mt-3 max-w-2xl mx-auto leading-relaxed">
            Most accidents happen not because obstacles are invisible — but because drivers lack{' '}
            <span className="text-drishti-300">reaction time</span> against sudden, non-linear movements.
          </p>
          <div className="mt-5 w-8 h-[2px] bg-gradient-to-r from-drishti-500 to-drishti-400/20 mx-auto rounded-full" />
          <p className="text-xs text-white/20 mt-4">Detection tells you what's there. DRISHTI tells you what's next.</p>
        </motion.div>
      </div>
    </section>
  )
}
