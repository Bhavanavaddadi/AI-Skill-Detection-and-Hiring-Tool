import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Sparkles, Zap, Target, Users, ArrowRight } from 'lucide-react'

const features = [
  {
    icon: Sparkles,
    iconBg: '#EDE9FE',
    iconColor: '#7C3AED',
    badge: 'Now with Gemini 2.5',
    badgeBg: '#F3F0FF',
    badgeColor: '#7C3AED',
    title: 'AI Analysis',
    desc: 'Ask anything about your career. Our AI agents answer with real, live market data.',
  },
  {
    icon: Zap,
    iconBg: '#FEF3C7',
    iconColor: '#D97706',
    badge: null,
    title: 'Career Advisor',
    desc: 'Centralize your career insights. No more guessing which skills you actually need.',
  },
  {
    icon: Target,
    iconBg: '#DBEAFE',
    iconColor: '#2563EB',
    badge: null,
    title: 'Smart Matching',
    desc: 'Match with the perfect roles without the chaos of searching hundreds of job postings.',
  },
  {
    icon: Users,
    iconBg: '#FEF9C3',
    iconColor: '#CA8A04',
    badge: null,
    title: 'Team Builder',
    desc: 'Simple, powerful, beautiful team structures built by AI in seconds.',
  },
]

export default function Landing() {
  const navigate = useNavigate()

  return (
    <div style={{ background: '#FFFFFF', minHeight: '100vh', fontFamily: 'Inter, system-ui, sans-serif' }}>

      {/* ── Hero ── */}
      <section style={{ paddingTop: 128, paddingBottom: 72, textAlign: 'center', paddingLeft: 24, paddingRight: 24 }}>
        <div style={{ maxWidth: 760, margin: '0 auto' }}>
          <motion.h1
            initial={{ opacity: 0, y: 18 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.55, ease: [0.25, 0.46, 0.45, 0.94] }}
            style={{
              fontSize: 'clamp(2.4rem, 5.5vw, 3.75rem)',
              fontWeight: 800,
              lineHeight: 1.1,
              color: '#111111',
              marginBottom: 24,
              letterSpacing: '-0.025em',
            }}
          >
            Analyze, hire, grow.
            <br />
            With AI at your side.
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            style={{
              fontSize: '1.125rem',
              color: '#6B7280',
              marginBottom: 40,
              lineHeight: 1.65,
              maxWidth: 560,
              margin: '0 auto 40px',
            }}
          >
            AI Career Intelligence is the connected platform where better,
            faster career decisions happen.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.2 }}
          >
            <button
              onClick={() => navigate('/career')}
              onMouseEnter={e => { e.currentTarget.style.background = '#000000' }}
              onMouseLeave={e => { e.currentTarget.style.background = '#111111' }}
              style={{
                background: '#111111',
                color: 'white',
                padding: '13px 26px',
                borderRadius: 8,
                fontSize: 15,
                fontWeight: 600,
                border: 'none',
                cursor: 'pointer',
                display: 'inline-flex',
                alignItems: 'center',
                gap: 8,
                transition: 'background 0.15s',
              }}
            >
              Get started free
              <ArrowRight style={{ width: 16, height: 16 }} />
            </button>
          </motion.div>
        </div>
      </section>

      {/* ── Feature Cards ── */}
      <section style={{ background: '#F9FAFB', padding: '64px 24px 80px' }}>
        <div style={{
          maxWidth: 1100,
          margin: '0 auto',
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(230px, 1fr))',
          gap: 16,
        }}>
          {features.map(({ icon: Icon, iconBg, iconColor, badge, badgeBg, badgeColor, title, desc }, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.06 * i + 0.25, duration: 0.4 }}
              style={{
                background: 'white',
                border: '1px solid #E5E7EB',
                borderRadius: 12,
                padding: '22px 22px 28px',
                cursor: 'default',
                transition: 'box-shadow 0.2s, border-color 0.2s',
              }}
              onMouseEnter={e => {
                e.currentTarget.style.boxShadow = '0 4px 20px rgba(0,0,0,0.08)'
                e.currentTarget.style.borderColor = '#D1D5DB'
              }}
              onMouseLeave={e => {
                e.currentTarget.style.boxShadow = 'none'
                e.currentTarget.style.borderColor = '#E5E7EB'
              }}
            >
              {/* Icon row */}
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 12, flexWrap: 'wrap' }}>
                <div style={{
                  width: 34, height: 34, borderRadius: 8,
                  background: iconBg,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  flexShrink: 0,
                }}>
                  <Icon style={{ width: 17, height: 17, color: iconColor }} />
                </div>
                <span style={{ fontWeight: 700, fontSize: 15, color: '#111111' }}>{title}</span>
                {badge && (
                  <span style={{
                    fontSize: 11, fontWeight: 600, padding: '3px 8px', borderRadius: 20,
                    background: badgeBg, color: badgeColor, flexShrink: 0,
                    border: `1px solid ${badgeColor}33`,
                  }}>
                    {badge}
                  </span>
                )}
              </div>

              <p style={{ fontSize: 14, color: '#6B7280', lineHeight: 1.65, margin: 0 }}>{desc}</p>

              <div style={{ marginTop: 16, display: 'flex', alignItems: 'center', gap: 4, fontSize: 13, fontWeight: 500, color: '#374151', cursor: 'pointer' }}
                onMouseEnter={e => { e.currentTarget.style.color = '#111111' }}
                onMouseLeave={e => { e.currentTarget.style.color = '#374151' }}
              >
                Learn more <ArrowRight style={{ width: 13, height: 13 }} />
              </div>
            </motion.div>
          ))}
        </div>
      </section>

    </div>
  )
}
