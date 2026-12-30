// Small REST client. The login token is kept in localStorage.
const KEY = 'nutri-token'
export const token = {
  get: () => { try { return localStorage.getItem(KEY) } catch { return null } },
  set: (t) => { try { t ? localStorage.setItem(KEY, t) : localStorage.removeItem(KEY) } catch { /* private mode */ } },
}
let onExpired = () => {}
export const setOnExpired = (f) => { onExpired = f }

export async function api(path, { method = 'GET', body, form } = {}) {
  const headers = {}
  if (token.get()) headers.Authorization = `Bearer ${token.get()}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  let r
  try {
    r = await fetch('/api' + path, { method, headers, body: form ?? (body !== undefined ? JSON.stringify(body) : undefined) })
  } catch { throw new Error('The server cannot be reached. Check that the backend is running.') }
  if (r.status === 204) return null
  const data = await r.json().catch(() => null)
  if (!r.ok) {
    if (r.status === 401 && token.get()) { token.set(null); onExpired() }
    const d = data?.detail
    throw new Error(typeof d === 'string' ? d : Array.isArray(d) ? d.map((e) => `${e.loc?.at(-1) ?? ''}: ${e.msg.replace('Value error, ', '')}`).join('. ') : 'Something went wrong on the server.')
  }
  return data
}
export const post = (p, body) => api(p, { method: 'POST', body })
export const put = (p, body) => api(p, { method: 'PUT', body })
export const del = (p) => api(p, { method: 'DELETE' })

export const localDay = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
export const shiftDay = (day, n) => { const [y, m, d] = day.split('-').map(Number); return localDay(new Date(y, m - 1, d + n)) }
export const niceDay = (day) => { const [y, m, d] = day.split('-').map(Number); return new Date(y, m - 1, d).toLocaleDateString('en', { weekday: 'short', day: 'numeric', month: 'short' }) }
