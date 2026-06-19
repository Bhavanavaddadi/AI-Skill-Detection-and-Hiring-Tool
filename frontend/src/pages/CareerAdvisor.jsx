import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Zap, AlertCircle, RefreshCw, CheckCircle, Database, GitBranch, Loader2 } from 'lucide-react'

import FileUpload from '../components/FileUpload'
import ReadinessScore from '../components/ReadinessScore'
import SkillGapCard from '../components/SkillGapCard'
import CareerTimeline from '../components/CareerTimeline'
import CourseList from '../components/CourseList'
import StreamingText from '../components/StreamingText'
import GraphModal from '../components/GraphModal'
import ProjectBenchmark from '../components/ProjectBenchmark'
import { streamCareerAnalysis, api, scraperApi, analyzeProjects } from '../api/client'

export default function CareerAdvisor() {
  const [file, setFile] = useState(null)
  const [targetRole, setTargetRole] = useState('')
  const [loading, setLoading] = useState(false)
  const [streamText, setStreamText] = useState('')
  const [result, setResult] = useState(null)
  const [courses, setCourses] = useState([])
  const [projectBenchmark, setProjectBenchmark] = useState(null)
  const [error, setError] = useState('')

  const [marketStatus, setMarketStatus] = useState(null)
  const [scraping, setScraping] = useState(false)
  const [scrapeError, setScrapeError] = useState('')
  const [showGraph, setShowGraph] = useState(false)
  const pollRef = useRef(null)

  useEffect(() => {
    scraperApi.status().then(r => setMarketStatus(r.data)).catch(() => {})
    return () => clearInterval(pollRef.current)
  }, [])

  const startScrape = async () => {
    setScrapeError('')
    setScraping(true)
    try {
      await scraperApi.run()
    } catch (e) {
      const msg = e.response?.data?.detail || e.message
      if (e.response?.status !== 409) {
        setScrapeError(msg)
        setScraping(false)
        return
      }
    }
    pollRef.current = setInterval(async () => {
      try {
        const { data } = await scraperApi.status()
        setMarketStatus(data)
        if (!data.running) {
          clearInterval(pollRef.current)
          setScraping(false)
        }
      } catch {
        clearInterval(pollRef.current)
        setScraping(false)
      }
    }, 4000)
  }

  const formatDate = iso => {
    if (!iso) return 'Never'
    const d = new Date(iso)
    return d.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
  }

  const totalItems = marketStatus?.total_items || 0
  const lastRun = marketStatus?.last_run || null
  const isRunning = scraping || marketStatus?.running

  const handleAnalyze = async () => {
    if (!file) { setError('Please upload a PDF resume first.'); return }
    setError('')
    setResult(null)
    setCourses([])
    setProjectBenchmark(null)
    setStreamText('')
    setLoading(true)

    const formData = new FormData()
    formData.append('file', file)
    if (targetRole) formData.append('target_role', targetRole)

    let accumulated = ''

    try {
      for await (const chunk of streamCareerAnalysis(formData)) {
        if (chunk.type === 'text') {
          accumulated += chunk.data
          setStreamText(accumulated)
        }
      }

      const fd2 = new FormData()
      fd2.append('file', file)
      if (targetRole) fd2.append('target_role', targetRole)
      const { data } = await api.post('/resume/analyze', fd2)
      setResult(data)

      const followUps = []
      if (data.missing_skills?.length) {
        followUps.push(
          api.post('/resume/courses', data.missing_skills)
            .then(r => setCourses(r.data.courses || []))
            .catch(() => {})
        )
      }
      const fd3 = new FormData()
      fd3.append('file', file)
      if (targetRole) fd3.append('target_role', targetRole)
      followUps.push(
        analyzeProjects(fd3)
          .then(r => setProjectBenchmark(r.data))
          .catch(() => {})
      )
      await Promise.all(followUps)
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Analysis failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ background: '#FFFFFF', minHeight: '100vh' }}>
      <div className="max-w-5xl mx-auto px-6 sm:px-8" style={{ paddingTop: 88, paddingBottom: 64 }}>
        <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}>
          <p className="label mb-2">Career Advisor</p>
          <h1 className="text-3xl font-bold text-ink-100 mb-1.5" style={{ letterSpacing: '-0.02em' }}>
            Resume <span className="gradient-text">Analysis</span>
          </h1>
          <p className="text-sm text-ink-500 mb-10">
            Upload your resume for a comprehensive AI-powered career analysis.
          </p>
        </motion.div>

        {/* Market Data Panel */}
        <div className="card p-5 mb-5 flex flex-col sm:flex-row sm:items-center gap-4">
          <div className="flex items-center gap-3 flex-1 min-w-0">
            <div
              className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0"
              style={lastRun
                ? { background: 'rgba(5,150,105,0.1)', border: '1px solid rgba(5,150,105,0.2)' }
                : { background: 'rgba(0,0,0,0.05)' }
              }
            >
              <Database className={`w-4 h-4 ${lastRun ? 'text-neon-green' : 'text-ink-500'}`} />
            </div>
            <div className="min-w-0">
              <p className="text-sm font-medium text-ink-200">Live Market Intelligence</p>
              <p className="text-xs text-ink-500 truncate">
                {isRunning
                  ? 'Scraping job boards, GitHub, Reddit, HN…'
                  : lastRun
                    ? `${totalItems.toLocaleString()} signals · Updated ${formatDate(lastRun)}`
                    : 'No market data — click Refresh to pull live job postings'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 flex-shrink-0 flex-wrap">
            {lastRun && !isRunning && (
              <span className="flex items-center gap-1.5 text-xs font-medium" style={{ color: '#059669' }}>
                <CheckCircle className="w-3.5 h-3.5" />
                Active
              </span>
            )}
            {isRunning && (
              <span className="flex items-center gap-1.5 text-xs font-medium" style={{ color: '#D97706' }}>
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                Running
              </span>
            )}
            {scrapeError && <p className="text-xs" style={{ color: '#EF4444' }}>{scrapeError}</p>}

            <button
              onClick={() => setShowGraph(true)}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-ink-400 transition-all"
              style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}
              onMouseEnter={e => { e.currentTarget.style.borderColor = '#D1D5DB'; e.currentTarget.style.background = 'rgba(0,0,0,0.07)' }}
              onMouseLeave={e => { e.currentTarget.style.borderColor = '#E5E7EB'; e.currentTarget.style.background = 'rgba(0,0,0,0.04)' }}
            >
              <GitBranch className="w-3.5 h-3.5 text-gold-400" />
              Skill Tree
            </button>

            <button
              onClick={startScrape}
              disabled={isRunning}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-ink-400 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
              style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isRunning ? 'animate-spin' : ''}`} />
              {isRunning ? 'Scraping' : 'Refresh'}
            </button>
          </div>
        </div>

        {/* Input Section */}
        <div className="card p-6 sm:p-8 mb-5">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
            <FileUpload onFileSelect={setFile} />
            <div>
              <p className="label mb-2.5">Target Role</p>
              <input
                type="text"
                value={targetRole}
                onChange={e => setTargetRole(e.target.value)}
                placeholder="e.g. Machine Learning Engineer"
                className="input-glass"
              />
              <p className="text-xs text-ink-500 mt-2">Leave blank for general career analysis</p>
            </div>
          </div>

          {error && (
            <div
              className="flex items-center gap-2.5 text-sm rounded-xl px-4 py-3 mb-5"
              style={{ background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)', color: '#EF4444' }}
            >
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              {error}
            </div>
          )}

          <button
            onClick={handleAnalyze}
            disabled={loading || !file}
            className="btn-primary flex items-center gap-2 px-6 py-3"
          >
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4" />}
            {loading ? 'Analyzing…' : 'Analyze Resume'}
          </button>
        </div>

        {/* Streaming Output */}
        <StreamingText text={streamText} isStreaming={loading} />

        {/* Structured Results */}
        <AnimatePresence>
          {result && (
            <motion.div
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4 }}
              className="space-y-5 mt-5"
            >
              {/* Score + Summary */}
              <div className="card p-6 sm:p-8">
                <div className="flex flex-col md:flex-row gap-8 items-center md:items-start">
                  <ReadinessScore score={result.readiness_score || 0} />
                  <div className="flex-1 min-w-0">
                    <p className="label mb-3">Career Summary</p>
                    <p className="text-sm text-ink-400 leading-relaxed">{result.summary}</p>
                    {result.alternative_roles?.length > 0 && (
                      <div className="mt-6">
                        <p className="label mb-3">Alternative Roles</p>
                        <div className="flex flex-wrap gap-2">
                          {result.alternative_roles.map((r, i) => (
                            <span
                              key={i}
                              className="text-xs px-3 py-1.5 rounded-full text-ink-400"
                              style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}
                            >
                              {r.role || r}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              <SkillGapCard strengths={result.strengths} missingSkills={result.missing_skills} />

              {result.market_insights && (
                <div className="card p-6 sm:p-8">
                  <div className="flex items-center gap-2.5 mb-5">
                    <Database className="w-4 h-4 text-gold-400" />
                    <h2 className="text-sm font-semibold text-ink-100">Live Market Insights</h2>
                    <span
                      className="text-xs px-2.5 py-0.5 rounded-full font-medium text-gold-400"
                      style={{ background: 'rgba(37,99,235,0.08)', border: '1px solid rgba(37,99,235,0.2)' }}
                    >
                      from real job postings
                    </span>
                  </div>
                  <p className="text-sm text-ink-400 leading-relaxed whitespace-pre-line">{result.market_insights}</p>

                  {result.market_context?.trending_in_community_you_lack?.length > 0 && (
                    <div className="mt-6 pt-6" style={{ borderTop: '1px solid #F3F4F6' }}>
                      <p className="label mb-4">Trending skills you don't have yet</p>
                      <div className="flex flex-wrap gap-2">
                        {result.market_context.trending_in_community_you_lack.slice(0, 10).map((s, i) => (
                          <span
                            key={i}
                            className="text-xs px-3 py-1.5 rounded-full font-medium"
                            style={{ background: 'rgba(217,119,6,0.08)', border: '1px solid rgba(217,119,6,0.2)', color: '#D97706' }}
                          >
                            {s.skill}{' '}
                            <span className="opacity-50">· {s.community_mentions}</span>
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {result.market_context?.skills_that_pair_with_yours?.length > 0 && (
                    <div className="mt-5 pt-5" style={{ borderTop: '1px solid #F3F4F6' }}>
                      <p className="label mb-4">Skills that pair with yours</p>
                      <div className="flex flex-wrap gap-2">
                        {result.market_context.skills_that_pair_with_yours.slice(0, 8).map((s, i) => (
                          <span
                            key={i}
                            className="text-xs px-3 py-1.5 rounded-full font-medium"
                            style={{ background: 'rgba(5,150,105,0.08)', border: '1px solid rgba(5,150,105,0.2)', color: '#059669' }}
                          >
                            {s.skill}{' '}
                            <span className="opacity-50">pairs with {s.pairs_with}</span>
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              <CareerTimeline careerPath={result.career_path} />
              {courses.length > 0 && <CourseList courses={courses} />}
              {projectBenchmark && <ProjectBenchmark data={projectBenchmark} />}
            </motion.div>
          )}
        </AnimatePresence>

        {showGraph && <GraphModal onClose={() => setShowGraph(false)} />}
      </div>
    </div>
  )
}
