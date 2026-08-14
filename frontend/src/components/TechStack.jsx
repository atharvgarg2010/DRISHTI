import { motion } from 'framer-motion'

const items = [
  {
    label: 'Perception & AI',
    items: ['YOLO11n / YOLOv8n', 'OpenCV', 'ByteTrack'],
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />,
  },
  {
    label: 'Backend',
    items: ['Python 3.11', 'FastAPI', 'WebSockets'],
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M5 12h14M5 12a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v4a2 2 0 01-2 2M5 12a2 2 0 00-2 2v4a2 2 0 002 2h14a2 2 0 002-2v-4a2 2 0 00-2-2m-2-4h.01M17 16h.01" />,
  },
  {
    label: 'Frontend',
    items: ['React 18', 'Vite', 'Tailwind CSS'],
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 5a1 1 0 011-1h14a1 1 0 011 1v2a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM4 13a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H5a1 1 0 01-1-1v-6zM16 13a1 1 0 011-1h2a1 1 0 011 1v6a1 1 0 01-1 1h-2a1 1 0 01-1-1v-6z" />,
  },
  {
    label: 'Visualization',
    items: ['HTML5 Canvas', 'SVG Overlays', 'React Components'],
    icon: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />,
  },
]

const container = { hidden: {}, visible: { transition: { staggerChildren: 0.08 } } }
const child = { hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0, transition: { duration: 0.4, ease: [0.16, 1, 0.3, 1] } } }

export default function TechStack() {
  return (
    <section id="tech" className="relative py-28 overflow-hidden">
      <div className="absolute inset-0 bg-grid opacity-10" />

      <div className="relative max-w-6xl mx-auto px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.5 }}
          className="text-center mb-14"
        >
          <span className="text-[11px] font-semibold text-drishti-400/60 uppercase tracking-[0.15em]">Technology</span>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white mt-3 mb-3">
            Built With{' '}
            <span className="text-gradient">Modern Tools</span>
          </h2>
          <p className="text-sm sm:text-base text-white/25 max-w-xl mx-auto">A lean stack for real-time performance.</p>
        </motion.div>

        <motion.div variants={container} initial="hidden" whileInView="visible" viewport={{ once: true, margin: '-50px' }} className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {items.map(cat => (
            <motion.div key={cat.label} variants={child} className="group rounded-xl p-5 bg-white/[0.015] border border-white/[0.04] hover:border-drishti-500/20 transition-all duration-500">
              <div className="flex items-center gap-2.5 mb-4">
                <div className="w-8 h-8 rounded-lg bg-drishti-500/10 text-drishti-400 flex items-center justify-center group-hover:bg-drishti-500/20 transition-all">
                  <svg className="w-[16px] h-[16px]" fill="none" stroke="currentColor" viewBox="0 0 24 24">{cat.icon}</svg>
                </div>
                <h3 className="text-[11px] font-semibold text-drishti-400/60 uppercase tracking-wider">{cat.label}</h3>
              </div>
              <div className="space-y-2.5">
                {cat.items.map(item => (
                  <div key={item} className="flex items-center gap-2.5">
                    <div className="w-1 h-1 rounded-full bg-drishti-500/30 group-hover:bg-drishti-400/60 transition-all" />
                    <span className="text-[13px] text-white/40 group-hover:text-white/60 transition-all">{item}</span>
                  </div>
                ))}
              </div>
            </motion.div>
          ))}
        </motion.div>

        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="mt-10 text-center"
        >
          <p className="text-xs text-white/15 flex items-center justify-center gap-2">
            <svg className="w-3.5 h-3.5 text-drishti-500/30" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
            </svg>
            Simple &bull; Explainable &bull; Reliable
          </p>
        </motion.div>
      </div>
    </section>
  )
}
