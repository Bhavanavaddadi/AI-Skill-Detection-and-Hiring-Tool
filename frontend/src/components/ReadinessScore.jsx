import { CircularProgressbar, buildStyles } from 'react-circular-progressbar'
import 'react-circular-progressbar/dist/styles.css'
import { motion } from 'framer-motion'
import { useEffect, useState } from 'react'

function getColor(score) {
  if (score >= 75) return '#2563EB'
  if (score >= 50) return '#0EA5E9'
  return '#EF4444'
}

function getLabel(score) {
  if (score >= 80) return 'Excellent'
  if (score >= 65) return 'Good'
  if (score >= 45) return 'Developing'
  return 'Beginner'
}

export default function ReadinessScore({ score = 0 }) {
  const [display, setDisplay] = useState(0)

  useEffect(() => {
    let start = 0
    const end = score
    const duration = 1200
    const step = (end / duration) * 16
    const timer = setInterval(() => {
      start += step
      if (start >= end) {
        setDisplay(end)
        clearInterval(timer)
      } else {
        setDisplay(Math.round(start))
      }
    }, 16)
    return () => clearInterval(timer)
  }, [score])

  const color = getColor(score)

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.85 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.5, ease: [0.34, 1.56, 0.64, 1] }}
      className="flex flex-col items-center gap-3 flex-shrink-0"
    >
      <div className="w-32 h-32 rounded-full" style={{ boxShadow: `0 4px 16px ${color}22` }}>
        <CircularProgressbar
          value={display}
          maxValue={100}
          text={`${display}`}
          styles={buildStyles({
            textSize: '22px',
            textColor: color,
            pathColor: color,
            trailColor: '#F3F4F6',
            pathTransitionDuration: 0.1,
          })}
        />
      </div>
      <div className="text-center">
        <p className="label">Readiness Score</p>
        <p className="text-sm font-semibold mt-1" style={{ color }}>{getLabel(score)}</p>
      </div>
    </motion.div>
  )
}
