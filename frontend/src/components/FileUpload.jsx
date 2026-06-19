import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, X } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

export default function FileUpload({ onFileSelect, label = 'Upload Resume (PDF)' }) {
  const [file, setFile] = useState(null)

  const onDrop = useCallback((accepted) => {
    if (accepted[0]) {
      setFile(accepted[0])
      onFileSelect(accepted[0])
    }
  }, [onFileSelect])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
  })

  const clear = (e) => {
    e.stopPropagation()
    setFile(null)
    onFileSelect(null)
  }

  return (
    <div className="w-full">
      <p className="label mb-2.5">{label}</p>
      <div
        {...getRootProps()}
        className="relative rounded-xl p-7 text-center cursor-pointer transition-all duration-200"
        style={{
          border: isDragActive
            ? '2px dashed #2563EB'
            : file
            ? '2px dashed #0EA5E9'
            : '2px dashed #D1D5DB',
          background: isDragActive
            ? 'rgba(37,99,235,0.04)'
            : file
            ? 'rgba(14,165,233,0.04)'
            : '#F9FAFB',
        }}
      >
        <input {...getInputProps()} />
        <AnimatePresence mode="wait">
          {file ? (
            <motion.div
              key="file"
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.96 }}
              className="flex items-center justify-center gap-3"
            >
              <div
                className="w-9 h-9 rounded-lg flex items-center justify-center flex-shrink-0"
                style={{ background: 'rgba(14,165,233,0.1)', border: '1px solid rgba(14,165,233,0.2)' }}
              >
                <FileText className="w-4 h-4 text-neon-cyan" />
              </div>
              <div className="text-left min-w-0">
                <p className="text-sm font-medium text-ink-100 truncate max-w-xs">{file.name}</p>
                <p className="text-xs text-ink-500">{(file.size / 1024).toFixed(0)} KB</p>
              </div>
              <button
                onClick={clear}
                className="ml-2 p-1.5 rounded-lg transition-colors flex-shrink-0"
                style={{ background: 'rgba(0,0,0,0.05)', color: '#6B7280' }}
                onMouseEnter={e => { e.currentTarget.style.color = '#EF4444' }}
                onMouseLeave={e => { e.currentTarget.style.color = '#6B7280' }}
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </motion.div>
          ) : (
            <motion.div
              key="upload"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              <div
                className="w-12 h-12 rounded-xl mx-auto mb-3 flex items-center justify-center"
                style={isDragActive
                  ? { background: 'rgba(37,99,235,0.08)', border: '1px solid rgba(37,99,235,0.2)' }
                  : { background: 'rgba(0,0,0,0.05)' }
                }
              >
                <Upload className={`w-5 h-5 ${isDragActive ? 'text-gold-400' : 'text-ink-600'}`} />
              </div>
              <p className="text-sm text-ink-400">
                {isDragActive ? 'Release to upload' : 'Drag & drop your PDF here'}
              </p>
              <p className="text-xs text-ink-500 mt-1">or click to browse</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}
