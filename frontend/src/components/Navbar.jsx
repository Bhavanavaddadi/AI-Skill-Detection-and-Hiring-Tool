import { Link, useLocation, useNavigate } from 'react-router-dom'

const links = [
  { to: '/',       label: 'Home' },
  { to: '/career', label: 'Career Advisor' },
  { to: '/hr',     label: 'HR Recruiter' },
]

export default function Navbar() {
  const { pathname } = useLocation()
  const navigate = useNavigate()

  return (
    <nav style={{
      position: 'fixed', top: 0, left: 0, right: 0, zIndex: 50,
      background: 'rgba(255,255,255,0.95)',
      backdropFilter: 'blur(14px)',
      WebkitBackdropFilter: 'blur(14px)',
      borderBottom: '1px solid #E5E7EB',
      fontFamily: 'Inter, system-ui, sans-serif',
    }}>
      <div style={{
        maxWidth: 1200, margin: '0 auto', padding: '0 28px',
        height: 60, display: 'flex', alignItems: 'center', justifyContent: 'space-between',
      }}>

        {/* Logo */}
        <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: 10, textDecoration: 'none', flexShrink: 0 }}>
          <div style={{
            width: 32, height: 32, borderRadius: 8, background: '#111111',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            color: 'white', fontWeight: 800, fontSize: 11, letterSpacing: '-0.01em',
          }}>
            AI
          </div>
          <span style={{ fontWeight: 600, fontSize: 14.5, color: '#111111', letterSpacing: '-0.01em' }}>
            AI Career Intelligence
          </span>
        </Link>

        {/* Nav links */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          {links.map(({ to, label }) => (
            <Link
              key={to}
              to={to}
              style={{
                padding: '6px 14px', fontSize: 14, fontWeight: 500,
                color: pathname === to ? '#111111' : '#6B7280',
                textDecoration: 'none', borderRadius: 8,
                background: pathname === to ? '#F3F4F6' : 'transparent',
                transition: 'color 0.15s, background 0.15s',
              }}
            >
              {label}
            </Link>
          ))}
        </div>

        {/* Right actions */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 4, flexShrink: 0 }}>
          <button
            style={{
              padding: '7px 14px', fontSize: 14, fontWeight: 500,
              color: '#6B7280', background: 'transparent', border: 'none',
              cursor: 'pointer', borderRadius: 8, transition: 'color 0.15s',
            }}
            onMouseEnter={e => { e.currentTarget.style.color = '#111111' }}
            onMouseLeave={e => { e.currentTarget.style.color = '#6B7280' }}
          >
            Log in
          </button>
          <button
            onClick={() => navigate('/career')}
            style={{
              background: '#111111', color: 'white', padding: '8px 18px',
              borderRadius: 8, fontSize: 14, fontWeight: 600, border: 'none',
              cursor: 'pointer', transition: 'background 0.15s',
            }}
            onMouseEnter={e => { e.currentTarget.style.background = '#000000' }}
            onMouseLeave={e => { e.currentTarget.style.background = '#111111' }}
          >
            Get started free
          </button>
        </div>
      </div>
    </nav>
  )
}
