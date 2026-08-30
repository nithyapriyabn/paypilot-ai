const DEFAULT_API_BASE_URL = 'http://localhost:8001'

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL
).replace(/\/+$/, '')

let activeSessionId: string | undefined

export async function queryAgent(question: string) {
  const res = await fetch(`${API_BASE_URL}/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question,
      session_id: activeSessionId,
    }),
  })

  if (!res.ok) throw new Error(`Server error: ${res.status}`)

  const data = await res.json()

  if (data.session_id) {
    activeSessionId = data.session_id
  }

  return {
    response: data.response,
    status: data.status,
    session_id: data.session_id,
    widgets: data.widgets || [],
  }
}
