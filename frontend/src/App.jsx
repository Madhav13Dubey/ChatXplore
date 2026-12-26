import { useCallback, useEffect, useRef, useState } from 'react'
import Dashboard from './Dashboard'
import DotGrid from './DotGrid'
import Landing, { Dropzone } from './Landing'
import Progress from './Progress'
import { chatUsers } from './chatUsers'
import { THEMES, applyTheme } from './theme'

const initialDark = () => {
  const saved = localStorage.getItem('cx-dark')
  return saved !== null ? saved === '1' : matchMedia('(prefers-color-scheme: dark)').matches
}

// Sends the chat ahead of time so the server has it parsed (and cached) by the time "Show analysis" is clicked.
// Nothing waits for this, and a failure is harmless: /api/analyze does the same work and reports any error.
function prepare(file) {
  const body = new FormData()
  body.append('file', file)
  fetch('/api/users', { method: 'POST', body }).catch(() => {})
}

// XHR (not fetch) so we get real upload progress
function analyzeReq(file, user, onProgress) {
  return new Promise((resolve, reject) => {
    const body = new FormData()
    body.append('file', file)
    if (user) body.append('user', user)
    const x = new XMLHttpRequest()
    x.open('POST', '/api/analyze')
    x.upload.onprogress = (e) => e.lengthComputable && onProgress(e.loaded / e.total)
    x.upload.onload = () => onProgress(1)
    x.onerror = () => reject(new Error('Could not reach the server. Is it running?'))
    x.onload = () => {
      let json = {}
      try { json = JSON.parse(x.responseText) } catch { /* non-JSON error body */ }
      x.status >= 200 && x.status < 300 ? resolve(json) : reject(new Error(json.error || 'Something went wrong. Try again.'))
    }
    x.send(body)
  })
}

export default function App() {
  const [dark, setDark] = useState(initialDark)
  const mode = dark ? 'dark' : 'light'
  const T = THEMES[mode]

  const [file, setFile] = useState(null)
  const [users, setUsers] = useState([])
  const [user, setUser] = useState('Overall')
  const [ran, setRan] = useState(false)
  const [data, setData] = useState(null)
  const [run, setRun] = useState(0) // remount Dashboard on every result so the count-up replays
  const [loading, setLoading] = useState(false)
  const [upload, setUpload] = useState(0) // real upload fraction 0..1
  const [error, setError] = useState('')
  const replace = useRef(null)

  useEffect(() => { applyTheme(mode); localStorage.setItem('cx-dark', dark ? '1' : '0') }, [mode, dark])

  // The free API server sleeps when idle and needs up to a minute to start, so wake it as soon as the page opens
  useEffect(() => { fetch('/api/health').catch(() => {}) }, [])

  // Spotlight: cards glow where the pointer is
  useEffect(() => {
    const move = (e) => {
      const c = e.target.closest?.('.kpi,.steps li,.caps li,.mini div')
      if (!c) return
      const r = c.getBoundingClientRect()
      c.style.setProperty('--mx', `${e.clientX - r.left}px`)
      c.style.setProperty('--my', `${e.clientY - r.top}px`)
    }
    addEventListener('mousemove', move)
    return () => removeEventListener('mousemove', move)
  }, [])

  const analyze = useCallback(async (f, u) => {
    setLoading(true); setError(''); setUpload(0)
    try { setData(await analyzeReq(f, u, setUpload)); setRun((n) => n + 1) } catch (e) { setError(e.message) } finally { setLoading(false) }
  }, [])

  const onFile = async (f) => {
    setError('')
    if (!f.name.toLowerCase().endsWith('.txt')) { setError('Please choose the extracted .txt file, not the .zip.'); return }
    try {
      const names = chatUsers(await f.text())
      prepare(f)
      setFile(f); setUsers(names); setUser('Overall'); setRan(false); setData(null)
    } catch (e) { setError(e.message) }
  }

  const onUser = (u) => { setUser(u); if (ran) analyze(file, u) }
  const onShow = () => { setRan(true); analyze(file, user) }

  const landing = !file

  return (
    <>
      <DotGrid active={landing} />
      <div className="app">
        <header className="topbar">
          <div className="logo"><i>C</i>ChatDetective</div>
          <span className="tag"><b />Private · your chat is never stored</span>
          <label className="switch">
            <input type="checkbox" role="switch" checked={dark} onChange={(e) => setDark(e.target.checked)} />
            <span className="track"><span className="thumb" /></span>
            Dark mode
          </label>
        </header>
        <div className="rule" />

        {landing ? (
          <Landing T={T} onFile={onFile} error={error} />
        ) : (
          <>
            <div className="toolbar">
              <div className="field">
                <label>File</label>
                <div className="chip">
                  <span>{file.name}</span>
                  <button onClick={() => replace.current.click()}>Replace</button>
                  <input ref={replace} type="file" accept=".txt" hidden onChange={(e) => e.target.files[0] && onFile(e.target.files[0])} />
                </div>
              </div>
              <div className="field">
                <label htmlFor="who">Analyze for</label>
                <select id="who" className="select" value={user} onChange={(e) => onUser(e.target.value)}>
                  {users.map((u) => <option key={u}>{u}</option>)}
                </select>
              </div>
              <button className="btn primary" onClick={onShow} style={{ minHeight: 42 }}>Show analysis</button>
            </div>
            {error && <div className="alert" role="alert">{error}</div>}
            {!ran && (
              <div className="empty"><b>File loaded</b>Select a person (or Overall), then choose Show analysis.</div>
            )}
            <Progress active={loading} upload={upload} skeleton={!data} />
            {ran && data && (
              <div className={loading ? 'loading' : ''} aria-busy={loading}>
                <Dashboard key={run} data={data} T={T} mode={mode} />
              </div>
            )}
          </>
        )}
        <div className="foot">ChatDetective · Your chat is analyzed in memory and never stored.</div>
      </div>
    </>
  )
}
