import { useEffect, useState } from 'react'

const STEPS = ['Upload', 'Read messages', 'Crunch stats', 'Build charts']
const LABEL = ['Uploading your chat', 'Reading messages', 'Crunching numbers', 'Building charts', 'Done']
const HINT = ['Usually takes a few seconds', 'Larger chats take longer', 'Almost there', 'Finishing up', 'Ready']
const CUTS = [0, 18, 45, 75]

// The server gives no real progress, so: upload = real bytes (0-18%), analysis = eases towards 92% and waits,
// 100% only when the result arrives. Step names are estimated from the percentage, not reported by the server.
export default function Progress({ active, upload, skeleton }) {
  const [p, setP] = useState(0)
  const [show, setShow] = useState(false)
  const [slow, setSlow] = useState(false)

  useEffect(() => {
    if (!active) { setP((v) => (show ? 100 : v)); const t = setTimeout(() => setShow(false), 450); return () => clearTimeout(t) }
    setShow(true); setP(0)
  }, [active]) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!active) return
    const t = setInterval(() => setP((v) => (upload < 1 ? Math.max(v, upload * 18) : v + (92 - v) * 0.025)), 80)
    return () => clearInterval(t)
  }, [active, upload])

  useEffect(() => {
    setSlow(false)
    if (!active) return
    const t = setTimeout(() => setSlow(true), 10000)
    return () => clearTimeout(t)
  }, [active])

  if (!show) return null
  const s = p >= 100 ? 4 : CUTS.filter((c) => p >= c).length - 1
  return (
    <div className={`prog${active ? '' : ' fin'}`}>
      <div className="prog-top"><i style={{ width: `${p}%` }} /></div>
      <div className="card prog-card" role="status" aria-live="polite">
        <div className="prog-row"><span>{LABEL[s]}</span><span className="pct">{Math.floor(p)}%</span></div>
        <div className="prog-trk" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow={Math.floor(p)}><i style={{ width: `${p}%` }} /></div>
        <div className="prog-steps">
          {STEPS.map((n, i) => <div key={n} className={i < s ? 'ok' : i === s ? 'on' : ''}><s />{n}</div>)}
        </div>
        <div className="prog-hint">{active && slow ? 'Still working. The server may be waking up, which can take up to a minute.' : HINT[s]}</div>
      </div>
      {active && skeleton && <div className="prog-sk"><div /><div /><div /><div /></div>}
    </div>
  )
}
