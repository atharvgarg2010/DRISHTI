import { useState } from 'react'
import { motion } from 'framer-motion'

export default function Waitlist() {
  const [email, setEmail] = useState('')
  const [status, setStatus] = useState('idle')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!email) return
    setStatus('submitting')
    setTimeout(() => {
      setStatus('success')
      setEmail('')
      setTimeout(() => setStatus('idle'), 3000)
    }, 1000)
  }

  return (
    <section className="relative py-28 overflow-hidden">
      <div className="absolute inset-0 bg-gradient-to-b from-dark-800 via-drishti-500/[0.02] to-dark-800" />
      <div className="absolute inset-0 bg-grid opacity-20" />
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-drishti-500/[0.03] rounded-full blur-3xl" />

      <div className="relative max-w-lg mx-auto px-6 text-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.5 }}
        >
          <span className="text-[11px] font-semibold text-drishti-400/60 uppercase tracking-[0.15em]">Stay Updated</span>
          <h2 className="text-3xl sm:text-4xl font-bold text-white mt-3 mb-3">
            Join the{' '}
            <span className="text-gradient">Waitlist</span>
          </h2>
          <p className="text-sm text-white/25 mb-8">
            Be the first to know when DRISHTI launches. Early access, updates, and behind-the-scenes insights.
          </p>
        </motion.div>

        <motion.form
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-80px' }}
          transition={{ duration: 0.5, delay: 0.1 }}
          onSubmit={handleSubmit}
          className="flex flex-col sm:flex-row gap-3"
        >
          <div className="flex-1 relative">
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              required
              className="w-full px-4 py-2.5 rounded-xl bg-white/[0.03] border border-white/[0.06] text-white/80 text-sm placeholder:text-white/15 outline-none focus:border-drishti-500/40 focus:bg-white/[0.05] transition-all duration-300"
            />
          </div>
          <button
            type="submit"
            disabled={status === 'submitting'}
            className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-drishti-600 to-drishti-500 text-white text-sm font-semibold hover:from-drishti-500 hover:to-drishti-400 disabled:opacity-50 transition-all duration-300 shrink-0"
          >
            {status === 'submitting' ? (
              <span className="flex items-center gap-2">
                <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Joining...
              </span>
            ) : status === 'success' ? (
              <span className="flex items-center gap-2">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
                Joined!
              </span>
            ) : (
              'Join Waitlist'
            )}
          </button>
        </motion.form>

        <motion.p
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="text-[11px] text-white/15 mt-4"
        >
          No spam. Unsubscribe anytime.
        </motion.p>
      </div>
    </section>
  )
}
