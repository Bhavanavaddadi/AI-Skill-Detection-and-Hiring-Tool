import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Users, Target, AlertCircle, ChevronRight, Check, Loader2 } from 'lucide-react'

import FileUpload from '../components/FileUpload'
import TeamStructure from '../components/TeamStructure'
import { api } from '../api/client'

const STEPS = ['Describe Project', 'Review Team', 'Benchmark Candidate']

export default function HRRecruiter() {
  const [step, setStep] = useState(0)
  const [description, setDescription] = useState('')
  const [teamRoles, setTeamRoles] = useState([])
  const [file, setFile] = useState(null)
  const [benchmarkResults, setBenchmarkResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const generateTeam = async () => {
    if (description.trim().length < 20) {
      setError('Please provide a more detailed project description (at least 20 characters).')
      return
    }
    setError('')
    setLoading(true)
    try {
      const { data } = await api.post('/hr/team', { project_description: description })
      setTeamRoles(data.team_structure || [])
      setStep(1)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate team structure.')
    } finally {
      setLoading(false)
    }
  }

  const benchmarkCandidate = async () => {
    if (!file) { setError('Please upload a candidate resume PDF.'); return }
    setError('')
    setLoading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('team_structure', JSON.stringify(teamRoles))
      const { data } = await api.post('/hr/benchmark', formData)
      setBenchmarkResults(data.benchmark_results || [])
      setStep(2)
    } catch (err) {
      setError(err.response?.data?.detail || 'Benchmarking failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ background: '#FFFFFF', minHeight: '100vh' }}>
      <div className="max-w-5xl mx-auto px-6 sm:px-8" style={{ paddingTop: 88, paddingBottom: 64 }}>
        <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}>
          <p className="label mb-2">HR Recruiter</p>
          <h1 className="text-3xl font-bold text-ink-100 mb-1.5" style={{ letterSpacing: '-0.02em' }}>
            Team <span className="gradient-text">Builder</span>
          </h1>
          <p className="text-sm text-ink-500 mb-10">
            Describe your project, get an AI-generated team structure, then benchmark any candidate against every role.
          </p>
        </motion.div>

        {/* Step indicator */}
        <div className="flex items-center gap-2 mb-10 flex-wrap">
          {STEPS.map((s, i) => (
            <div key={i} className="flex items-center gap-2">
              <div
                className="flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-medium transition-all"
                style={
                  i === step
                    ? { background: '#111111', color: 'white' }
                    : i < step
                    ? { background: 'rgba(37,99,235,0.08)', border: '1px solid rgba(37,99,235,0.25)', color: '#2563EB' }
                    : { background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB', color: '#9CA3AF' }
                }
              >
                <span className="w-4 h-4 flex items-center justify-center flex-shrink-0">
                  {i < step
                    ? <Check className="w-3 h-3" />
                    : <span style={{ fontSize: '11px' }}>{i + 1}</span>
                  }
                </span>
                <span className="hidden sm:inline">{s}</span>
              </div>
              {i < STEPS.length - 1 && (
                <ChevronRight className="w-3.5 h-3.5 text-ink-600 flex-shrink-0" />
              )}
            </div>
          ))}
        </div>

        {error && (
          <div
            className="flex items-center gap-2.5 text-sm rounded-xl px-4 py-3 mb-6"
            style={{ background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)', color: '#EF4444' }}
          >
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            {error}
          </div>
        )}

        <AnimatePresence mode="wait">
          {step === 0 && (
            <motion.div
              key="step0"
              initial={{ opacity: 0, x: 16 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -16 }}
              transition={{ duration: 0.3 }}
              className="card p-6 sm:p-8"
            >
              <div className="flex items-center gap-2.5 mb-5">
                <div
                  className="w-7 h-7 rounded-lg flex items-center justify-center"
                  style={{ background: 'rgba(37,99,235,0.1)', border: '1px solid rgba(37,99,235,0.2)' }}
                >
                  <Users className="w-3.5 h-3.5 text-gold-400" />
                </div>
                <h2 className="text-sm font-semibold text-ink-100">Describe Your Project</h2>
              </div>
              <textarea
                value={description}
                onChange={e => setDescription(e.target.value)}
                placeholder="Describe your project in detail. E.g.: We're building an AI-powered healthcare platform that uses machine learning to predict patient outcomes. We need to handle real-time data pipelines, a mobile app for patients, and a clinical dashboard for doctors..."
                rows={6}
                className="input-glass resize-none mb-5"
              />
              <button
                onClick={generateTeam}
                disabled={loading}
                className="btn-primary flex items-center gap-2 px-6 py-3"
              >
                {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Users className="w-4 h-4" />}
                {loading ? 'Generating Team…' : 'Generate Ideal Team'}
              </button>
            </motion.div>
          )}

          {step >= 1 && (
            <motion.div
              key="step1"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3 }}
              className="space-y-5"
            >
              <div className="card p-6 sm:p-8">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center gap-2.5">
                    <div
                      className="w-7 h-7 rounded-lg flex items-center justify-center"
                      style={{ background: 'rgba(37,99,235,0.1)', border: '1px solid rgba(37,99,235,0.2)' }}
                    >
                      <Users className="w-3.5 h-3.5 text-gold-400" />
                    </div>
                    <h2 className="text-sm font-semibold text-ink-100">Generated Team Structure</h2>
                    <span
                      className="text-xs text-ink-500 px-2 py-0.5 rounded-full"
                      style={{ background: 'rgba(0,0,0,0.04)', border: '1px solid #E5E7EB' }}
                    >
                      {teamRoles.length} roles
                    </span>
                  </div>
                  <button
                    onClick={() => { setStep(0); setTeamRoles([]); setBenchmarkResults([]) }}
                    className="text-xs text-ink-500 hover:text-ink-300 transition-colors"
                  >
                    Start over
                  </button>
                </div>
                <TeamStructure roles={teamRoles} benchmarkResults={benchmarkResults} />
              </div>

              {step === 1 && (
                <div className="card p-6 sm:p-8">
                  <div className="flex items-center gap-2.5 mb-5">
                    <div
                      className="w-7 h-7 rounded-lg flex items-center justify-center"
                      style={{ background: 'rgba(124,58,237,0.1)', border: '1px solid rgba(124,58,237,0.2)' }}
                    >
                      <Target className="w-3.5 h-3.5 text-neon-violet" />
                    </div>
                    <h2 className="text-sm font-semibold text-ink-100">Benchmark a Candidate</h2>
                  </div>
                  <FileUpload onFileSelect={setFile} label="Upload Candidate Resume (PDF)" />
                  <button
                    onClick={benchmarkCandidate}
                    disabled={loading || !file}
                    className="btn-primary mt-5 flex items-center gap-2 px-6 py-3"
                  >
                    {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Target className="w-4 h-4" />}
                    {loading ? 'Benchmarking…' : 'Benchmark Candidate'}
                  </button>
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
