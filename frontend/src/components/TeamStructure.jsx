import { motion } from 'framer-motion'
import { Star, Info } from 'lucide-react'

function VerdictBadge({ verdict }) {
  const styles = {
    'Strong Fit':  { color: '#059669', bg: 'rgba(5,150,105,0.08)',   border: 'rgba(5,150,105,0.25)' },
    'Good Fit':    { color: '#2563EB', bg: 'rgba(37,99,235,0.08)',   border: 'rgba(37,99,235,0.25)' },
    'Partial Fit': { color: '#D97706', bg: 'rgba(217,119,6,0.08)',   border: 'rgba(217,119,6,0.25)' },
    'Not a Fit':   { color: '#EF4444', bg: 'rgba(239,68,68,0.08)',   border: 'rgba(239,68,68,0.25)' },
  }
  const s = styles[verdict] || { color: '#6B7280', bg: 'rgba(0,0,0,0.04)', border: '#E5E7EB' }
  return (
    <span
      className="text-xs px-2.5 py-1 rounded-full font-medium"
      style={{ color: s.color, background: s.bg, border: `1px solid ${s.border}` }}
    >
      {verdict}
    </span>
  )
}

function ScoreBar({ score }) {
  const color = score >= 75 ? '#2563EB' : score >= 50 ? '#0EA5E9' : '#EF4444'
  return (
    <div className="w-full rounded-full h-1.5 mt-2" style={{ background: '#F3F4F6' }}>
      <motion.div
        initial={{ width: 0 }}
        animate={{ width: `${score}%` }}
        transition={{ duration: 0.8, ease: 'easeOut' }}
        className="h-1.5 rounded-full"
        style={{ background: color }}
      />
    </div>
  )
}

export default function TeamStructure({ roles = [], benchmarkResults = [] }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {roles.map((role, i) => {
        const bench = benchmarkResults.find(b => b.role === role.role)
        return (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.06, duration: 0.3 }}
            className="surface p-5"
          >
            <div className="flex items-start justify-between gap-2 mb-3">
              <div>
                <h4 className="text-sm font-semibold text-ink-100">{role.role}</h4>
                <p className="text-xs text-ink-500 mt-0.5">
                  {role.level} · {role.headcount} needed
                </p>
              </div>
              {bench && <VerdictBadge verdict={bench.verdict} />}
            </div>

            {bench ? (
              <>
                <div className="flex items-center justify-between text-xs mb-1.5">
                  <span className="text-ink-500">Candidate Fit</span>
                  <span className="font-semibold text-ink-200">{bench.fit_score}%</span>
                </div>
                <ScoreBar score={bench.fit_score} />
                <div className="mt-4 space-y-2.5">
                  {bench.strengths && (
                    <div className="flex items-start gap-2">
                      <Star className="w-3.5 h-3.5 flex-shrink-0 mt-0.5" style={{ color: '#2563EB' }} />
                      <p className="text-xs text-ink-400 leading-relaxed">{bench.strengths}</p>
                    </div>
                  )}
                  {bench.recommendation && (
                    <div className="flex items-start gap-2">
                      <Info className="w-3.5 h-3.5 text-ink-500 flex-shrink-0 mt-0.5" />
                      <p className="text-xs text-ink-400 leading-relaxed">{bench.recommendation}</p>
                    </div>
                  )}
                </div>
              </>
            ) : (
              <div className="mt-3">
                <p className="label mb-2.5">Required Skills</p>
                <div className="flex flex-wrap gap-1.5">
                  {role.required_skills?.slice(0, 6).map((s, j) => (
                    <span
                      key={j}
                      className="text-xs px-2.5 py-1 rounded-full text-ink-400"
                      style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}
                    >
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </motion.div>
        )
      })}
    </div>
  )
}
