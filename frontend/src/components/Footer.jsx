import { motion } from 'framer-motion'

const links = [
  { label: 'Problem', href: '#problem' },
  { label: 'Pipeline', href: '#pipeline' },
  { label: 'Features', href: '#features' },
  { label: 'Tech', href: '#tech' },
]

export default function Footer() {
  return (
    <footer className="relative border-t border-white/[0.03]">
      <div className="absolute inset-0 bg-gradient-to-b from-drishti-500/[0.01] to-transparent pointer-events-none" />

      <div className="relative max-w-6xl mx-auto px-6 lg:px-8 py-12">
        <div className="flex flex-col md:flex-row items-center justify-between gap-6">
          <motion.div
            initial={{ opacity: 0, y: 15 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4 }}
            className="flex items-center gap-3"
          >
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-drishti-500 to-drishti-600 flex items-center justify-center">
              <span className="text-white font-bold text-xs">D</span>
            </div>
            <div>
              <span className="font-semibold text-sm text-white/60">DRISHTI</span>
              <p className="text-[11px] text-white/20">Dynamic Road Intelligence & Safety Technology Interface</p>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 15 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: 0.05 }}
            className="flex items-center gap-5 text-xs"
          >
            {links.map(l => (
              <a key={l.label} href={l.href} className="text-white/25 hover:text-drishti-400 transition-all">{l.label}</a>
            ))}
          </motion.div>
        </div>

        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4, delay: 0.1 }}
          className="mt-8 pt-6 border-t border-white/[0.03] flex flex-col sm:flex-row items-center justify-between gap-3"
        >
          <p className="text-xs text-white/15">&copy; {new Date().getFullYear()} DRISHTI.</p>
          <p className="text-xs text-white/15 flex items-center gap-2">
            <span className="w-1 h-1 rounded-full bg-drishti-500 animate-pulse" />
            AI-Powered Road Safety Intelligence
          </p>
        </motion.div>
      </div>
    </footer>
  )
}
