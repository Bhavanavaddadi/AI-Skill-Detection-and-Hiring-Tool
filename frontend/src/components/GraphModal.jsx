import { useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X, GitBranch, Loader2, AlertCircle } from 'lucide-react'
import { scraperApi } from '../api/client'

function SkillBubble({ name, size, type }) {
  const base = type === 'role' ? 12 : 10
  const fontSize = Math.min(base + Math.log1p(size) * 1.2, 17)
  const style = type === 'role'
    ? { background: 'rgba(37,99,235,0.08)', border: '1px solid rgba(37,99,235,0.2)', color: '#2563EB' }
    : { background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB', color: '#374151' }
  return (
    <span
      className="inline-flex items-center px-3 py-1.5 rounded-full cursor-default transition-all"
      style={{ ...style, fontSize: `${fontSize}px` }}
      title={`${name} · ${size} mentions`}
    >
      {name}
      {size > 1 && <span className="ml-1.5 opacity-40 text-xs">·{size}</span>}
    </span>
  )
}

export default function GraphModal({ onClose }) {
  const [stats, setStats] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    scraperApi.graphStats()
      .then(r => setStats(r.data))
      .catch(e => setError(e.response?.data?.detail || 'Failed to load graph data. Run a scrape first.'))
  }, [])

  return (
    <AnimatePresence>
      <motion.div
        className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-8"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
      >
        <div
          className="absolute inset-0 backdrop-blur-sm"
          style={{ background: 'rgba(0,0,0,0.45)' }}
          onClick={onClose}
        />

        <motion.div
          className="relative z-10 w-full max-w-3xl max-h-[85vh] overflow-y-auto card p-6 sm:p-8"
          initial={{ scale: 0.97, y: 16 }}
          animate={{ scale: 1, y: 0 }}
          exit={{ scale: 0.97, y: 16 }}
          transition={{ duration: 0.22 }}
        >
          <div className="flex items-center justify-between mb-7">
            <div className="flex items-center gap-2.5 min-w-0">
              <div
                className="w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0"
                style={{ background: 'rgba(37,99,235,0.1)', border: '1px solid rgba(37,99,235,0.2)' }}
              >
                <GitBranch className="w-3.5 h-3.5 text-gold-400" />
              </div>
              <h2 className="text-sm font-semibold text-ink-100">Skill Knowledge Graph</h2>
              {stats && (
                <span
                  className="text-xs px-2.5 py-0.5 rounded-full text-ink-400 whitespace-nowrap"
                  style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}
                >
                  {stats.skill_nodes} skills · {stats.role_nodes} roles · {stats.edges} edges
                </span>
              )}
            </div>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg text-ink-500 transition-all flex-shrink-0 ml-4"
              style={{ background: 'rgba(0,0,0,0.04)' }}
              onMouseEnter={e => { e.currentTarget.style.background = 'rgba(0,0,0,0.08)' }}
              onMouseLeave={e => { e.currentTarget.style.background = 'rgba(0,0,0,0.04)' }}
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {!stats && !error && (
            <div className="flex items-center justify-center py-20 gap-2.5 text-ink-500">
              <Loader2 className="w-4 h-4 animate-spin text-gold-400" />
              <span className="text-sm">Loading graph data…</span>
            </div>
          )}

          {error && (
            <div
              className="flex items-center gap-2.5 text-sm rounded-xl px-4 py-3"
              style={{ background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)', color: '#EF4444' }}
            >
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              {error}
            </div>
          )}

          {stats && (
            <div className="space-y-7">
              <section>
                <p className="label mb-4">Top Skills by Mentions</p>
                <div className="flex flex-wrap gap-2">
                  {stats.top_skills_by_mentions?.map((s, i) => (
                    <SkillBubble key={i} name={s.skill} size={s.mentions} type="skill" />
                  ))}
                </div>
              </section>

              {stats.trending_in_community?.length > 0 && (
                <section>
                  <p className="label mb-4">Trending in Community</p>
                  <div className="flex flex-wrap gap-2">
                    {stats.trending_in_community.map((s, i) => (
                      <span
                        key={i}
                        className="text-xs px-3 py-1.5 rounded-full font-medium"
                        style={{ background: 'rgba(217,119,6,0.08)', border: '1px solid rgba(217,119,6,0.2)', color: '#D97706' }}
                      >
                        {s.skill}
                        <span className="ml-1.5 opacity-50">
                          {s.community_mentions} community · {s.job_mentions} jobs
                        </span>
                      </span>
                    ))}
                  </div>
                </section>
              )}

              {stats.top_cooccurring_pairs?.length > 0 && (
                <section>
                  <p className="label mb-4">Top Skill Pairs</p>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {stats.top_cooccurring_pairs.map((p, i) => (
                      <div
                        key={i}
                        className="flex items-center gap-2.5 surface px-4 py-2.5 text-sm"
                      >
                        <span className="font-medium text-gold-400">{p.skill1}</span>
                        <span className="text-ink-600">+</span>
                        <span className="font-medium text-gold-400">{p.skill2}</span>
                        <span className="ml-auto text-xs text-ink-500">{p.count}×</span>
                      </div>
                    ))}
                  </div>
                </section>
              )}
            </div>
          )}
        </motion.div>
      </motion.div>
    </AnimatePresence>
  )
}
