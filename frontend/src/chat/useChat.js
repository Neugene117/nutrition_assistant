import { useCallback, useEffect, useRef, useState } from 'react'
import { api, del, localDay, post } from '../api'

/** All conversations of the user: the list, the open one, and sending a message. The open conversation is kept in the address, so a reload returns to it. */
export function useChat({ simple }) {
  const [list, setList] = useState(null), [id, setId] = useState(null), [msgs, setMsgs] = useState([])
  const [busy, setBusy] = useState(false), [loading, setLoading] = useState(false), [error, setError] = useState('')
  const now = useRef(null) // the conversation on screen; an answer that arrives after switching must not appear in another one
  const mark = (c) => { now.current = c; setId(c); const u = new URL(location.href); c ? u.searchParams.set('chat', c) : u.searchParams.delete('chat'); history.replaceState(history.state, '', u) }
  const refresh = useCallback(async () => { try { setList(await api('/assistant/conversations')) } catch (e) { setError(e.message); setList((l) => l ?? []) } }, [])

  const open = useCallback(async (c) => {
    mark(c); setMsgs([]); setError(''); setLoading(true)
    try { const r = await api(`/assistant/conversations/${c}`); if (now.current === c) setMsgs(r.messages) } catch (e) { if (now.current === c) { mark(null); setError(e.message) } } finally { setLoading(false) }
  }, [])
  const create = useCallback(() => { mark(null); setMsgs([]); setError('') }, [])
  useEffect(() => { refresh(); const c = +new URL(location.href).searchParams.get('chat'); if (c) open(c) }, [refresh, open])

  const send = useCallback(async (text) => {
    text = text.trim(); if (!text || busy) return null
    const from = now.current; setError(''); setBusy(true)
    const mine = { id: `u${Date.now()}`, role: 'user', text }; setMsgs((m) => [...m, mine])
    try {
      const r = await post('/assistant/chat', { text, conversation_id: from, day: localDay(), hour: new Date().getHours(), simple })
      if (now.current === from) { if (!from) mark(r.conversation_id); setMsgs((m) => [...m, { ...r, role: 'assistant' }]) }
      refresh(); return now.current === r.conversation_id ? r : null
    } catch (e) {
      if (now.current === from) { setError(e.message); setMsgs((m) => m.filter((x) => x !== mine)) }
      throw e
    } finally { setBusy(false) }
  }, [busy, refresh, simple])

  const rename = async (c, title) => { try { await api(`/assistant/conversations/${c}`, { method: 'PATCH', body: { title } }); refresh() } catch (e) { setError(e.message) } }
  const remove = async (c) => { try { await del(`/assistant/conversations/${c}`); if (now.current === c) create(); refresh() } catch (e) { setError(e.message) } }
  return { list, id, msgs, busy, loading, error, open, create, send, rename, remove }
}
