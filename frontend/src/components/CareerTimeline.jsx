import { motion } from 'framer-motion'
import { TrendingUp } from 'lucide-react'

export default function CareerTimeline({ careerPath = [] }) {
  if (!careerPath.length) return null

  return (
    <div className="card p-6 sm:p-8">
      <div className="flex items-center gap-2.5 mb-7">
        <div
          className="w-7 h-7 rounded-lg flex items-center justify-center"
          style={{ background: 'rgba(37,99,235,0.1)', border: '1px solid rgba(37,99,235,0.2)' }}
        >
          <TrendingUp className="w-3.5 h-3.5 text-gold-400" />
        </div>
        <h3 className="text-sm font-semibold text-ink-100">Career Trajectory</h3>
      </div>

      <div className="relative pl-12">
        <div
          className="absolute left-5 top-1 bottom-1 w-px"
          style={{ background: 'linear-gradient(180deg, #2563EB 0%, #7C3AED 100%)', opacity: 0.35 }}
        />
        <div className="space-y-4">
          {careerPath.map((step, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: -12 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.07, duration: 0.35 }}
              className="relative"
            >
              <div
                className="absolute -left-12 w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0"
                style={{
                  background: 'white',
                  border: '1.5px solid rgba(37,99,235,0.35)',
                  boxShadow: '0 2px 8px rgba(37,99,235,0.1)',
                }}
              >
                <span className="text-xs font-semibold" style={{ color: '#2563EB' }}>Y{step.year}</span>
              </div>
              <div className="surface p-4 hover:border-ink-650 transition-all">
                <p className="text-sm font-semibold text-ink-100">{step.role}</p>
                <p className="text-xs text-ink-500 mt-1 leading-relaxed">{step.milestone}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  )
}
