import { motion } from 'framer-motion'
import { CheckCircle2, XCircle } from 'lucide-react'

export default function SkillGapCard({ strengths = [], missingSkills = [] }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <motion.div
        initial={{ opacity: 0, x: -14 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ delay: 0.08, duration: 0.4 }}
        className="card p-6"
      >
        <div className="flex items-center gap-2.5 mb-4">
          <div
            className="w-6 h-6 rounded-md flex items-center justify-center"
            style={{ background: 'rgba(5,150,105,0.1)', border: '1px solid rgba(5,150,105,0.2)' }}
          >
            <CheckCircle2 className="w-3.5 h-3.5 text-neon-green" />
          </div>
          <h3 className="text-sm font-semibold text-ink-200">Your Strengths</h3>
        </div>
        <div className="flex flex-wrap gap-2">
          {strengths.map((s, i) => (
            <span
              key={i}
              className="px-3 py-1.5 rounded-full text-xs font-medium"
              style={{ background: 'rgba(5,150,105,0.08)', border: '1px solid rgba(5,150,105,0.2)', color: '#059669' }}
            >
              {s}
            </span>
          ))}
          {strengths.length === 0 && <p className="text-xs text-ink-500">No data</p>}
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, x: 14 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ delay: 0.14, duration: 0.4 }}
        className="card p-6"
      >
        <div className="flex items-center gap-2.5 mb-4">
          <div
            className="w-6 h-6 rounded-md flex items-center justify-center"
            style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.2)' }}
          >
            <XCircle className="w-3.5 h-3.5" style={{ color: '#EF4444' }} />
          </div>
          <h3 className="text-sm font-semibold text-ink-200">Skill Gaps</h3>
        </div>
        <div className="flex flex-wrap gap-2">
          {missingSkills.map((s, i) => (
            <span
              key={i}
              className="px-3 py-1.5 rounded-full text-xs font-medium"
              style={{ background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)', color: '#EF4444' }}
            >
              {s}
            </span>
          ))}
          {missingSkills.length === 0 && <p className="text-xs text-ink-500">No gaps found</p>}
        </div>
      </motion.div>
    </div>
  )
}
