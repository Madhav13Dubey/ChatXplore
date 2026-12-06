import { useRef, useState } from 'react'
import { Counter } from './Dashboard'

const HEADLINE = ['See', 'what', 'your', 'chats', 'really', 'say']
const STRIP = ['Message stats', 'Timelines', 'Weekly heatmap', 'Top users', 'Word cloud', 'Common words', 'Emoji analysis', 'Never stored']
const BAR_HEIGHTS = [0, 10, 22, 6, 30, 14, 38, 18, 32, 10]
const MINI = [['Messages', 12480], ['Words', 96214], ['Media', 1032], ['Links', 487]]

export function Dropzone({ onFile }) {
  const input = useRef(null)
  const [over, setOver] = useState(false)
  const pick = (f) => f && onFile(f)
  return (
    <div
      className={`dropzone${over ? ' over' : ''}`} role="button" tabIndex={0}
      onClick={() => input.current.click()}
      onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && input.current.click()}
      onDragOver={(e) => { e.preventDefault(); setOver(true) }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => { e.preventDefault(); setOver(false); pick(e.dataTransfer.files[0]) }}
    >
      <input ref={input} type="file" accept=".txt" hidden onChange={(e) => pick(e.target.files[0])} />
      <span className="btn">Upload</span>
      <small>Drag and drop a .txt file here · 200MB per file</small>
    </div>
  )
}

function Preview({ T }) {
  const S = T.series
  return (
    <div className="preview">
      <div className="bar"><span /><span /><span /><small>Sample preview</small></div>
      <div className="body">
        <div className="mini">
          {MINI.map(([t, v], i) => (
            <div key={t} style={{ '--c': S[i], '--n': v, '--d': i }}>
              <small>{t}</small>
              <b><Counter value={v} /></b>
            </div>
          ))}
        </div>
        <svg viewBox="0 0 420 170" role="img" aria-label="Sample message volume chart">
          <g className="grid-l"><line x1="0" y1="30" x2="420" y2="30" /><line x1="0" y1="80" x2="420" y2="80" /><line x1="0" y1="130" x2="420" y2="130" /></g>
          <g fill={S[1]} opacity=".9">
            {BAR_HEIGHTS.map((h, i) => (
              <rect key={i} className="pbar" style={{ '--b': i }} x={10 + i * 40} y={150 - h} width="22" height={h + 14} rx="2" />
            ))}
          </g>
          <polyline className="pline" fill="none" stroke={S[0]} strokeWidth="2.5"
            points="0,120 40,100 80,110 120,70 160,85 200,50 240,65 280,35 320,55 360,30 420,45" />
        </svg>
      </div>
    </div>
  )
}

const STEPS = [
  ['Export from WhatsApp', 'Open the chat, tap ⋮ → More → Export chat → Without media.'],
  ['Extract the zip', <>Unzip the download and keep the <b style={{ display: 'inline' }}>.txt</b> file.</>],
  ['Upload and analyze', 'Drop the file above, pick a person and view the dashboard.'],
]

export default function Landing({ T, onFile, error }) {
  const S = T.series
  const caps = [
    [S[0], 'Summary metrics', 'Messages, words, media and links'],
    [S[1], 'Timelines', 'Monthly and daily message volume'],
    [S[2], 'Activity', 'Busiest days, months and hours'],
    [S[3], 'Contributors', 'Share of messages per person'],
    [S[4], 'Language', 'Word cloud and most common words'],
    [S[0], 'Emoji', 'Frequency and distribution'],
  ]
  const strip = [...STRIP, ...STRIP, ...STRIP, ...STRIP]
  return (
    <>
      <div className="hero">
        <div>
          <p className="eyebrow">WhatsApp chat analytics</p>
          <h1 className="hero-title">
            {HEADLINE.map((w, i) => <span key={w} className={`w${w === 'really' ? ' shine' : ''}`} style={{ '--i': i }}>{w}</span>)}
          </h1>
          <p className="page-sub fade" style={{ animationDelay: '.8s' }}>
            Upload a chat export to explore message volume, activity patterns, top contributors, common words and emoji usage.
          </p>
          <div className="card upload">
            <h3>Upload your chat</h3>
            <p className="section-sub" style={{ margin: 0 }}>Select the extracted .txt file (not the .zip).</p>
            <Dropzone onFile={onFile} />
            {error && <div className="alert" role="alert">{error}</div>}
          </div>
        </div>
        <Preview T={T} />
      </div>

      <div className="marquee"><div className="track">{strip.map((t, i) => <span key={i}>{t}</span>)}</div></div>

      <p className="section-title" style={{ marginTop: '1.6rem' }}>How it works</p>
      <ol className="steps">
        {STEPS.map(([t, d], i) => (
          <li key={t} style={{ '--d': i }}><span className="n">{i + 1}</span><b>{t}</b><span className="d">{d}</span></li>
        ))}
      </ol>

      <p className="section-title" style={{ marginTop: '2rem' }}>What you get</p>
      <ul className="caps">
        {caps.map(([c, t, d], i) => (
          <li key={t} style={{ '--c': c, '--d': i }}><div><b>{t}</b><span>{d}</span></div></li>
        ))}
      </ul>
    </>
  )
}
