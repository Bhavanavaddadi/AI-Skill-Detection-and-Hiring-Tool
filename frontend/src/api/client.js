import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || '/api'

export const api = axios.create({
  baseURL: BASE_URL,
  timeout: 120000,
})

export const analyzeProjects = (formData) => api.post('/resume/projects', formData)

export const scraperApi = {
  run: () => api.post('/scraper/run'),
  status: () => api.get('/scraper/status'),
  graphStats: () => api.get('/scraper/graph/stats'),
  graphExport: () => api.get('/scraper/graph/export'),
}

export async function* streamCareerAnalysis(formData) {
  const response = await fetch(`${BASE_URL}/resume/stream`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const err = await response.json().catch(() => ({}))
    throw new Error(err.detail || 'Stream request failed')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop()

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const raw = line.slice(6).trim()
        if (raw === '[DONE]') return
        try {
          yield JSON.parse(raw)
        } catch {
          // skip malformed chunks
        }
      }
    }
  }
}
