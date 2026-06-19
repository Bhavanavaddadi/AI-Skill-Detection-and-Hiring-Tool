import { motion } from 'framer-motion'
import { BookOpen, Clock, ExternalLink } from 'lucide-react'

export default function CourseList({ courses = [] }) {
  if (!courses.length) return null

  return (
    <div className="card p-6 sm:p-8">
      <div className="flex items-center gap-2.5 mb-6">
        <div
          className="w-7 h-7 rounded-lg flex items-center justify-center"
          style={{ background: 'rgba(124,58,237,0.1)', border: '1px solid rgba(124,58,237,0.2)' }}
        >
          <BookOpen className="w-3.5 h-3.5 text-neon-violet" />
        </div>
        <h3 className="text-sm font-semibold text-ink-100">Recommended Courses</h3>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {courses.map((c, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.04, duration: 0.3 }}
            className="surface p-4 group transition-all"
            style={{ cursor: 'default' }}
            onMouseEnter={e => { e.currentTarget.style.borderColor = '#D1D5DB' }}
            onMouseLeave={e => { e.currentTarget.style.borderColor = '#E5E7EB' }}
          >
            <div className="flex items-start justify-between gap-2 mb-3">
              <p className="text-sm font-medium text-ink-100 leading-snug">{c.course_name}</p>
              {c.url && (
                <a
                  href={c.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex-shrink-0 opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  <ExternalLink className="w-3.5 h-3.5 text-gold-400" />
                </a>
              )}
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              <span
                className="text-xs px-2 py-0.5 rounded-full text-ink-400"
                style={{ background: 'rgba(0,0,0,0.05)', border: '1px solid #E5E7EB' }}
              >
                {c.platform}
              </span>
              <span
                className="text-xs px-2 py-0.5 rounded-full text-ink-500"
                style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}
              >
                {c.level}
              </span>
              {c.estimated_hours && (
                <span className="flex items-center gap-1 text-xs text-ink-500">
                  <Clock className="w-3 h-3" />
                  {c.estimated_hours}h
                </span>
              )}
            </div>
            <p className="text-xs text-ink-500 mt-2.5">
              For: <span className="font-medium text-gold-400">{c.skill}</span>
            </p>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
