import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  ChevronDown, ChevronUp, ArrowRight, Star, AlertTriangle,
  Lightbulb, Trophy, XCircle, Hammer, Clock, Zap
} from 'lucide-react'

const SCORE_COLORS = {
  Exceptional: { color: '#059669', bg: 'rgba(5,150,105,0.08)',  border: 'rgba(5,150,105,0.2)',  bar: '#059669' },
  Strong:      { color: '#2563EB', bg: 'rgba(37,99,235,0.08)',  border: 'rgba(37,99,235,0.2)',  bar: '#2563EB' },
  Average:     { color: '#D97706', bg: 'rgba(217,119,6,0.08)',  border: 'rgba(217,119,6,0.2)',  bar: '#D97706' },
  'Needs Work':{ color: '#EA580C', bg: 'rgba(234,88,12,0.08)', border: 'rgba(234,88,12,0.2)', bar: '#EA580C' },
  Weak:        { color: '#EF4444', bg: 'rgba(239,68,68,0.08)', border: 'rgba(239,68,68,0.2)', bar: '#EF4444' },
}

const DIFFICULTY_COLORS = {
  'Beginner-friendly': { color: '#059669', bg: 'rgba(5,150,105,0.08)',  border: 'rgba(5,150,105,0.2)' },
  'Intermediate':      { color: '#2563EB', bg: 'rgba(37,99,235,0.08)',  border: 'rgba(37,99,235,0.2)' },
  'Advanced':          { color: '#D97706', bg: 'rgba(217,119,6,0.08)',  border: 'rgba(217,119,6,0.2)' },
  'Expert':            { color: '#EF4444', bg: 'rgba(239,68,68,0.08)', border: 'rgba(239,68,68,0.2)' },
}

function ScoreBar({ score, label }) {
  const style = SCORE_COLORS[label] || SCORE_COLORS['Average']
  return (
    <div>
      <div className="flex items-center justify-between mb-1.5">
        <span className="text-xs text-ink-500">Project Score</span>
        <div className="flex items-center gap-2">
          <span
            className="text-xs px-2 py-0.5 rounded-full font-medium"
            style={{ color: style.color, background: style.bg, border: `1px solid ${style.border}` }}
          >
            {label}
          </span>
          <span className="text-sm font-bold" style={{ color: style.color }}>{score}/100</span>
        </div>
      </div>
      <div className="w-full rounded-full h-1.5" style={{ background: '#F3F4F6' }}>
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${score}%` }}
          transition={{ duration: 0.7, ease: 'easeOut' }}
          className="h-1.5 rounded-full"
          style={{ background: style.bar }}
        />
      </div>
    </div>
  )
}

function ProjectCard({ project, index }) {
  const [expanded, setExpanded] = useState(false)

  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.07, duration: 0.35 }}
      className="card p-5 sm:p-6"
    >
      <div
        className="flex items-start justify-between gap-4 cursor-pointer"
        onClick={() => setExpanded(v => !v)}
      >
        <div className="flex-1 min-w-0">
          <h3 className="text-sm font-semibold text-ink-100 mb-1">{project.name}</h3>
          {project.tech_stack?.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mt-2 mb-3">
              {project.tech_stack.map((t, i) => (
                <span
                  key={i}
                  className="text-xs px-2 py-0.5 rounded-full text-ink-400"
                  style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}
                >
                  {t}
                </span>
              ))}
            </div>
          )}
          <ScoreBar score={project.benchmark_score} label={project.score_label} />
        </div>
        <button
          className="p-1.5 rounded-lg text-ink-500 flex-shrink-0 mt-0.5 transition-all"
          style={{ background: 'rgba(0,0,0,0.04)' }}
          onMouseEnter={e => { e.currentTarget.style.background = 'rgba(0,0,0,0.08)' }}
          onMouseLeave={e => { e.currentTarget.style.background = 'rgba(0,0,0,0.04)' }}
        >
          {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </button>
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.25 }}
            className="overflow-hidden"
          >
            <div className="pt-5 mt-4 space-y-5" style={{ borderTop: '1px solid #F3F4F6' }}>
              {project.current_description && (
                <div>
                  <p className="label mb-2">Your Current Description</p>
                  <p className="text-xs text-ink-400 leading-relaxed bg-ink-900 px-4 py-3 rounded-xl" style={{ fontStyle: 'italic' }}>
                    "{project.current_description}"
                  </p>
                </div>
              )}

              {project.what_works && (
                <div className="flex items-start gap-2.5">
                  <div className="w-6 h-6 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5"
                    style={{ background: 'rgba(5,150,105,0.1)', border: '1px solid rgba(5,150,105,0.2)' }}>
                    <Star className="w-3.5 h-3.5 text-neon-green" />
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-ink-300 mb-1">What works</p>
                    <p className="text-xs text-ink-400 leading-relaxed">{project.what_works}</p>
                  </div>
                </div>
              )}

              {project.critical_gaps?.length > 0 && (
                <div className="flex items-start gap-2.5">
                  <div className="w-6 h-6 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5"
                    style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.2)' }}>
                    <AlertTriangle className="w-3.5 h-3.5" style={{ color: '#EF4444' }} />
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-ink-300 mb-2">Critical gaps</p>
                    <ul className="space-y-1">
                      {project.critical_gaps.map((g, i) => (
                        <li key={i} className="flex items-start gap-1.5 text-xs text-ink-400">
                          <span className="mt-1.5 w-1 h-1 rounded-full bg-ink-600 flex-shrink-0" />
                          {g}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}

              {project.top_company_version && (
                <div className="rounded-xl p-4"
                  style={{ background: 'rgba(37,99,235,0.04)', border: '1px solid rgba(37,99,235,0.15)' }}>
                  <div className="flex items-center gap-2 mb-2.5">
                    <Trophy className="w-3.5 h-3.5" style={{ color: '#2563EB' }} />
                    <p className="text-xs font-semibold" style={{ color: '#2563EB' }}>How a top-company engineer would write this</p>
                  </div>
                  <p className="text-xs leading-relaxed" style={{ color: '#374151' }}>{project.top_company_version}</p>
                </div>
              )}

              {project.specific_actions?.length > 0 && (
                <div className="flex items-start gap-2.5">
                  <div className="w-6 h-6 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5"
                    style={{ background: 'rgba(124,58,237,0.1)', border: '1px solid rgba(124,58,237,0.2)' }}>
                    <Lightbulb className="w-3.5 h-3.5 text-neon-violet" />
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-ink-300 mb-2">What to do</p>
                    <ul className="space-y-1.5">
                      {project.specific_actions.map((a, i) => (
                        <li key={i} className="flex items-start gap-2 text-xs text-ink-400">
                          <ArrowRight className="w-3.5 h-3.5 flex-shrink-0 mt-0.5 text-neon-violet" />
                          {a}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

function ProjectTypeGapCard({ gap, index }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.07, duration: 0.3 }}
      className="card p-5"
    >
      <div className="flex items-start gap-3 mb-3">
        <div className="w-6 h-6 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5"
          style={{ background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)' }}>
          <XCircle className="w-3.5 h-3.5" style={{ color: '#EF4444' }} />
        </div>
        <div>
          <h4 className="text-sm font-semibold text-ink-100">{gap.category}</h4>
          <p className="text-xs text-ink-500 mt-0.5">{gap.why_it_matters}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 mt-3">
        <div className="rounded-lg px-3 py-2.5"
          style={{ background: 'rgba(37,99,235,0.04)', border: '1px solid rgba(37,99,235,0.12)' }}>
          <p className="text-xs font-semibold mb-1" style={{ color: '#2563EB' }}>What top applicants have</p>
          <p className="text-xs text-ink-400 leading-relaxed">{gap.what_they_have}</p>
        </div>
        <div className="rounded-lg px-3 py-2.5"
          style={{ background: 'rgba(239,68,68,0.03)', border: '1px solid rgba(239,68,68,0.12)' }}>
          <p className="text-xs font-semibold mb-1" style={{ color: '#EF4444' }}>What you have</p>
          <p className="text-xs text-ink-400 leading-relaxed">{gap.what_you_have}</p>
        </div>
      </div>
    </motion.div>
  )
}

function RecommendedProjectCard({ proj, index }) {
  const [expanded, setExpanded] = useState(false)
  const diffStyle = DIFFICULTY_COLORS[proj.difficulty] || DIFFICULTY_COLORS['Intermediate']

  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.08, duration: 0.35 }}
      className="card p-5 sm:p-6"
    >
      <div className="flex items-start justify-between gap-4 cursor-pointer" onClick={() => setExpanded(v => !v)}>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-1.5">
            <span
              className="text-xs px-2 py-0.5 rounded-full font-medium"
              style={{ color: diffStyle.color, background: diffStyle.bg, border: `1px solid ${diffStyle.border}` }}
            >
              {proj.difficulty}
            </span>
            {proj.estimated_time && (
              <span className="flex items-center gap-1 text-xs text-ink-500">
                <Clock className="w-3 h-3" />
                {proj.estimated_time}
              </span>
            )}
          </div>
          <h4 className="text-sm font-semibold text-ink-100 mb-1">{proj.title}</h4>
          <p className="text-xs text-ink-500 leading-relaxed">{proj.one_liner}</p>
          {proj.tech_stack?.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mt-2.5">
              {proj.tech_stack.map((t, i) => (
                <span key={i} className="text-xs px-2 py-0.5 rounded-full text-ink-400"
                  style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}>
                  {t}
                </span>
              ))}
            </div>
          )}
        </div>
        <button
          className="p-1.5 rounded-lg text-ink-500 flex-shrink-0 mt-0.5 transition-all"
          style={{ background: 'rgba(0,0,0,0.04)' }}
          onMouseEnter={e => { e.currentTarget.style.background = 'rgba(0,0,0,0.08)' }}
          onMouseLeave={e => { e.currentTarget.style.background = 'rgba(0,0,0,0.04)' }}
        >
          {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </button>
      </div>

      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.25 }}
            className="overflow-hidden"
          >
            <div className="pt-5 mt-4 space-y-4" style={{ borderTop: '1px solid #F3F4F6' }}>
              {proj.why_this_project && (
                <div className="flex items-start gap-2.5">
                  <div className="w-6 h-6 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5"
                    style={{ background: 'rgba(37,99,235,0.1)', border: '1px solid rgba(37,99,235,0.2)' }}>
                    <Zap className="w-3.5 h-3.5 text-gold-400" />
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-ink-300 mb-1">Why this project works</p>
                    <p className="text-xs text-ink-400 leading-relaxed">{proj.why_this_project}</p>
                  </div>
                </div>
              )}

              {proj.key_features_to_build?.length > 0 && (
                <div className="flex items-start gap-2.5">
                  <div className="w-6 h-6 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5"
                    style={{ background: 'rgba(124,58,237,0.1)', border: '1px solid rgba(124,58,237,0.2)' }}>
                    <Hammer className="w-3.5 h-3.5 text-neon-violet" />
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-ink-300 mb-2">Key things to build</p>
                    <ul className="space-y-1.5">
                      {proj.key_features_to_build.map((f, i) => (
                        <li key={i} className="flex items-start gap-2 text-xs text-ink-400">
                          <ArrowRight className="w-3.5 h-3.5 flex-shrink-0 mt-0.5 text-neon-violet" />
                          {f}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}

              {proj.resume_bullet_preview && (
                <div className="rounded-xl p-4"
                  style={{ background: 'rgba(37,99,235,0.04)', border: '1px solid rgba(37,99,235,0.15)' }}>
                  <div className="flex items-center gap-2 mb-2">
                    <Trophy className="w-3.5 h-3.5" style={{ color: '#2563EB' }} />
                    <p className="text-xs font-semibold" style={{ color: '#2563EB' }}>How it looks on your resume once built</p>
                  </div>
                  <p className="text-xs leading-relaxed" style={{ color: '#374151', fontStyle: 'italic' }}>
                    {proj.resume_bullet_preview}
                  </p>
                </div>
              )}

              {proj.learning_signal && (
                <div className="rounded-xl px-4 py-3"
                  style={{ background: 'rgba(5,150,105,0.04)', border: '1px solid rgba(5,150,105,0.15)' }}>
                  <p className="text-xs font-semibold mb-1" style={{ color: '#059669' }}>Signal this sends to hiring managers</p>
                  <p className="text-xs text-ink-400 leading-relaxed">{proj.learning_signal}</p>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export default function ProjectBenchmark({ data }) {
  if (!data || !data.projects) return null

  const {
    projects, overall_project_score, overall_verdict,
    top_missing_pattern, priority_upgrade,
    project_type_gaps = [], recommended_projects = []
  } = data

  const overallStyle = overall_project_score >= 75
    ? SCORE_COLORS['Strong']
    : overall_project_score >= 50
    ? SCORE_COLORS['Average']
    : SCORE_COLORS['Needs Work']

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="space-y-4"
    >
      {/* Header card */}
      <div className="card p-6 sm:p-8">
        <div className="flex items-start justify-between gap-6 flex-wrap">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2.5 mb-4">
              <div className="w-7 h-7 rounded-lg flex items-center justify-center"
                style={{ background: 'rgba(124,58,237,0.1)', border: '1px solid rgba(124,58,237,0.2)' }}>
                <Trophy className="w-3.5 h-3.5 text-neon-violet" />
              </div>
              <h2 className="text-sm font-semibold text-ink-100">Project Benchmark vs Top Companies</h2>
            </div>
            {overall_verdict && (
              <p className="text-sm text-ink-400 leading-relaxed mb-5">{overall_verdict}</p>
            )}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {top_missing_pattern && (
                <div className="rounded-xl px-4 py-3"
                  style={{ background: 'rgba(239,68,68,0.05)', border: '1px solid rgba(239,68,68,0.15)' }}>
                  <p className="text-xs font-semibold mb-1" style={{ color: '#EF4444' }}>Biggest Pattern Missing</p>
                  <p className="text-xs text-ink-400 leading-relaxed">{top_missing_pattern}</p>
                </div>
              )}
              {priority_upgrade && (
                <div className="rounded-xl px-4 py-3"
                  style={{ background: 'rgba(37,99,235,0.05)', border: '1px solid rgba(37,99,235,0.15)' }}>
                  <p className="text-xs font-semibold mb-1" style={{ color: '#2563EB' }}>Fix This First</p>
                  <p className="text-xs text-ink-400 leading-relaxed">{priority_upgrade}</p>
                </div>
              )}
            </div>
          </div>

          <div className="flex flex-col items-center gap-1.5 flex-shrink-0">
            <div className="w-20 h-20 rounded-full flex flex-col items-center justify-center"
              style={{ background: overallStyle.bg, border: `2px solid ${overallStyle.border}` }}>
              <span className="text-2xl font-bold" style={{ color: overallStyle.color }}>{overall_project_score}</span>
              <span className="text-xs" style={{ color: overallStyle.color }}>/ 100</span>
            </div>
            <p className="text-xs text-ink-500">Overall</p>
          </div>
        </div>
      </div>

      {/* Your existing projects */}
      {projects.length > 0 ? (
        <div className="space-y-3">
          <p className="label px-1">Your Projects — Benchmarked ({projects.length})</p>
          {projects.map((project, i) => (
            <ProjectCard key={i} project={project} index={i} />
          ))}
        </div>
      ) : (
        <div className="card p-6 text-center" style={{ border: '1px dashed #D1D5DB' }}>
          <p className="text-sm text-ink-500">No projects section found in this resume.</p>
          <p className="text-xs text-ink-600 mt-1.5">Add a Projects section to your resume and re-analyze.</p>
        </div>
      )}

      {/* Project type gaps */}
      {project_type_gaps.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center gap-2.5 px-1 mt-2">
            <div className="w-5 h-5 rounded-md flex items-center justify-center"
              style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.2)' }}>
              <XCircle className="w-3 h-3" style={{ color: '#EF4444' }} />
            </div>
            <p className="label">Project Gaps vs Top-Company Applicants</p>
          </div>
          <p className="text-xs text-ink-500 px-1 -mt-1">
            These are project categories that engineers who land {" "}
            <span className="font-medium text-ink-300">top-company offers</span> consistently have — and you don't.
          </p>
          {project_type_gaps.map((gap, i) => (
            <ProjectTypeGapCard key={i} gap={gap} index={i} />
          ))}
        </div>
      )}

      {/* Recommended projects to build */}
      {recommended_projects.length > 0 && (
        <div className="space-y-3">
          <div className="flex items-center gap-2.5 px-1 mt-2">
            <div className="w-5 h-5 rounded-md flex items-center justify-center"
              style={{ background: 'rgba(5,150,105,0.1)', border: '1px solid rgba(5,150,105,0.2)' }}>
              <Hammer className="w-3 h-3 text-neon-green" />
            </div>
            <p className="label">Projects to Build — Close the Gap</p>
          </div>
          <p className="text-xs text-ink-500 px-1 -mt-1">
            Build these to bring your resume to the level of candidates who get calls from top companies.
          </p>
          {recommended_projects.map((proj, i) => (
            <RecommendedProjectCard key={i} proj={proj} index={i} />
          ))}
        </div>
      )}
    </motion.div>
  )
}
