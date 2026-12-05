import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Line, LineChart, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { ramp } from './theme'

const VS16 = '️' // forces colour presentation for symbol emojis (e.g. the red heart)
export const withEmoji = (e) => e + VS16

function Rot({ x, y, payload, angle, T }) {
  return (
    <text x={x} y={y + 6} transform={`rotate(${-angle}, ${x}, ${y})`} textAnchor="end" fill={T.muted} fontSize={11}>
      {payload.value}
    </text>
  )
}

const tip = (T) => ({
  contentStyle: { background: T.surface2, border: `1px solid ${T.border}`, borderRadius: 8, color: T.text, fontSize: 12 },
  labelStyle: { color: T.muted }, itemStyle: { color: T.text }, cursor: { fill: T.hover, stroke: T.border },
})

const axes = (T, data, angle, every) => (
  <>
    <CartesianGrid stroke={T.grid} vertical={false} />
    <XAxis dataKey="label" height={angle ? 70 : 28} interval={every ?? 0} tickLine={{ stroke: T.border }} axisLine={{ stroke: T.border }}
      tick={angle ? <Rot angle={angle} T={T} /> : { fill: T.muted, fontSize: 11 }} />
    <YAxis tickLine={{ stroke: T.border }} axisLine={{ stroke: T.border }} tick={{ fill: T.muted, fontSize: 11 }} width={42} />
    <Tooltip {...tip(T)} />
  </>
)

export function TimeChart({ data, T, color, area, angle }) {
  const every = Math.max(0, Math.ceil(data.length / 14) - 1)
  const Chart = area ? AreaChart : LineChart
  return (
    <ResponsiveContainer width="100%" height={area ? 340 : 320}>
      <Chart data={data} margin={{ top: 8, right: 12, left: 28, bottom: 0 }}>
        {axes(T, data, angle, every)}
        {area
          ? <Area type="linear" dataKey="value" stroke={color} strokeWidth={2} fill={color} fillOpacity={0.1} dot={false} />
          : <Line type="linear" dataKey="value" stroke={color} strokeWidth={1.6} dot={false} />}
      </Chart>
    </ResponsiveContainer>
  )
}

export function BarsChart({ data, T, color, height = 320 }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 8, right: 12, left: 16, bottom: 0 }}>
        {axes(T, data, 45)}
        <Bar dataKey="value" fill={color} radius={[2, 2, 0, 0]} maxBarSize={44} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export function Heatmap({ heat, T }) {
  const flat = heat.values.flat()
  const max = Math.max(1, ...flat)
  const cols = heat.cols.length
  return (
    <div style={{ overflowX: 'auto' }}>
      <div className="heat" style={{ gridTemplateColumns: `72px repeat(${cols}, minmax(22px, 1fr))`, minWidth: 640 }}>
        <span />
        {heat.cols.map((c) => <span key={c} className="clbl">{c}</span>)}
        {heat.rows.map((r, i) => (
          <Row key={r} label={r} values={heat.values[i]} max={max} T={T} cols={heat.cols} />
        ))}
      </div>
      <div className="heat-legend">
        <span>0</span>
        <i style={{ background: `linear-gradient(90deg, ${T.heat.join(',')})` }} />
        <span>{max}</span>
      </div>
    </div>
  )
}

function Row({ label, values, max, T, cols }) {
  return (
    <>
      <span className="lbl">{label}</span>
      {values.map((v, j) => (
        <span key={j} className="cell" style={{ background: ramp(T.heat, v / max) }} title={`${label} ${cols[j]}: ${v}`} />
      ))}
    </>
  )
}

export function WordBars({ data, T, color }) {
  return (
    <ResponsiveContainer width="100%" height={Math.max(120, data.length * 24 + 30)}>
      <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, left: 0, bottom: 0 }}>
        <CartesianGrid stroke={T.grid} horizontal={false} />
        <XAxis type="number" tickLine={{ stroke: T.border }} axisLine={{ stroke: T.border }} tick={{ fill: T.muted, fontSize: 11 }} />
        <YAxis type="category" dataKey="label" width={96} interval={0} tickLine={false} axisLine={{ stroke: T.border }}
          tick={{ fill: T.muted, fontSize: 12 }} />
        <Tooltip {...tip(T)} />
        <Bar dataKey="value" fill={color} radius={[0, 2, 2, 0]} barSize={14} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export function EmojiPie({ data, T }) {
  const top = data.slice(0, 5)
  const total = top.reduce((s, d) => s + d.value, 0)
  const rad = Math.PI / 180
  const labels = ({ cx, cy, midAngle, outerRadius, index, value }) => {
    const at = (r) => [cx + r * Math.cos(-midAngle * rad), cy + r * Math.sin(-midAngle * rad)]
    const [ix, iy] = at(outerRadius * 0.68)
    const [ex, ey] = at(outerRadius + 26)
    return (
      <g>
        <text x={ix} y={iy} fill="#fff" fontWeight={700} fontSize={13} textAnchor="middle" dominantBaseline="central">
          {((value / total) * 100).toFixed(1)}%
        </text>
        <text x={ex} y={ey} fontSize={28} textAnchor="middle" dominantBaseline="central">{withEmoji(top[index].label)}</text>
      </g>
    )
  }
  return (
    <ResponsiveContainer width="100%" height={380}>
      <PieChart>
        <Pie data={top} dataKey="value" nameKey="label" cx="50%" cy="50%" outerRadius={120} startAngle={90} endAngle={-270}
          stroke={T.surface} strokeWidth={2} labelLine={false} label={labels} isAnimationActive={false}>
          {top.map((d, i) => <Cell key={d.label} fill={T.series[i % T.series.length]} />)}
        </Pie>
        <Tooltip {...tip(T)} formatter={(v, n) => [v, withEmoji(n)]} />
      </PieChart>
    </ResponsiveContainer>
  )
}
