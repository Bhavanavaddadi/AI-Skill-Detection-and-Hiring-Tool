import { useEffect, useRef } from 'react'
import { motion } from 'framer-motion'

export default function StreamingText({ text, isStreaming }) {
  const ref = useRef(null)

  useEffect(() => {
    if (ref.current) ref.current.scrollTop = ref.current.scrollHeight
  }, [text])

  if (!text && !isStreaming) return null

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
      className="card p-6 sm:p-8"
    >
      <div className="flex items-center gap-3 mb-4">
        {isStreaming && (
          <div className="flex gap-1">
            <span
              className="w-1.5 h-1.5 rounded-full animate-bounce"
              style={{ background: '#2563EB', animationDelay: '0ms' }}
            />
            <span
              className="w-1.5 h-1.5 rounded-full animate-bounce"
              style={{ background: '#0EA5E9', animationDelay: '150ms' }}
            />
            <span
              className="w-1.5 h-1.5 rounded-full animate-bounce"
              style={{ background: '#7C3AED', animationDelay: '300ms' }}
            />
          </div>
        )}
        <p className="label">
          {isStreaming ? 'Analyzing your resume' : 'Analysis complete'}
        </p>
        {!isStreaming && text && (
          <span
            className="text-xs px-2 py-0.5 rounded-full font-medium"
            style={{ background: 'rgba(5,150,105,0.1)', border: '1px solid rgba(5,150,105,0.25)', color: '#059669' }}
          >
            Done
          </span>
        )}
      </div>
      <div
        ref={ref}
        className="max-h-64 overflow-y-auto text-sm leading-relaxed whitespace-pre-wrap font-mono rounded-xl p-4"
        style={{ background: '#F3F4F6', border: '1px solid #E5E7EB', color: '#374151' }}
      >
        {text}
        {isStreaming && (
          <span
            className="inline-block w-0.5 h-4 ml-0.5 animate-pulse"
            style={{ background: '#2563EB' }}
          />
        )}
      </div>
    </motion.div>
  )
}
