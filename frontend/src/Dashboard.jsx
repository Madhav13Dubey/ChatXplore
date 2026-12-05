import { BarsChart, EmojiPie, Heatmap, TimeChart, WordBars, withEmoji } from './charts'

export function Counter({ value }) {
  return (
    <>
      <span className="cnt" aria-hidden="true" />
      <span className="real">{value.toLocaleString('en-US')}</span>
    </>
  )
}

function Kpi({ label, value, color, d }) {
  return (
    <div className="kpi" style={{ '--c': color, '--n': value, '--d': d }}>
      <div className="l">{label}</div>
      <div className="v"><Counter value={value} /></div>
    </div>
  )
}

const Section = ({ title, sub, children }) => (
  <>
    <p className="section-title">{title}</p>
    <p className="section-sub">{sub}</p>
    {children}
  </>
)

const Group = ({ title, children }) => (
  <>
    <h2 className="group fade">{title}</h2>
    {children}
  </>
)

function Table({ columns, rows, right = [] }) {
  return (
    <div className="tbl-wrap">
      <table className="tbl">
        <thead><tr>{columns.map((c) => <th key={c} className={right.includes(c) ? 'r' : ''}>{c}</th>)}</tr></thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>{r.map((v, j) => <td key={j} className={right.includes(columns[j]) ? 'r' : ''}>{v}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function Dashboard({ data, T, mode }) {
  const S = T.series
  const { stats } = data
  return (
    <div>
      <h1 className="page-title">{data.user}</h1>
      <p className="page-sub">Chat analysis · {data.dateRange[0]} to {data.dateRange[1]}</p>

      <div className="kpis">
        <Kpi label="Messages" value={stats.messages} color={S[0]} d={0} />
        <Kpi label="Words" value={stats.words} color={S[1]} d={1} />
        <Kpi label="Media shared" value={stats.media} color={S[2]} d={2} />
        <Kpi label="Links shared" value={stats.links} color={S[3]} d={3} />
      </div>

      <Group title="Timelines">
        <Section title="Monthly" sub="Messages per month">
          <div className="card"><TimeChart data={data.monthly} T={T} color={S[0]} area angle={60} /></div>
        </Section>
        <Section title="Daily" sub="Messages per day">
          <div className="card"><TimeChart data={data.daily} T={T} color={S[1]} angle={45} /></div>
        </Section>
      </Group>

      <Group title="Activity">
        <Section title="Busiest periods" sub="Messages by weekday and by month">
          <div className="two">
            <div className="card"><div className="cap">By weekday</div><BarsChart data={data.weekday} T={T} color={S[0]} /></div>
            <div className="card"><div className="cap">By month</div><BarsChart data={data.month} T={T} color={S[2]} /></div>
          </div>
        </Section>
        <Section title="Weekly heatmap" sub="Message count by day and hour">
          <div className="card"><Heatmap heat={data.heatmap} T={T} /></div>
        </Section>
        {data.contributors && (
          <Section title="Contributors" sub="Share of messages per person">
            <div className="two wide-left">
              <div className="card"><BarsChart data={data.contributors.top} T={T} color={S[3]} /></div>
              <Table columns={['Name', 'Percent']} right={['Percent']}
                rows={data.contributors.table.map((r) => [r.name, r.percent])} />
            </div>
          </Section>
        )}
      </Group>

      <Group title="Language">
        <div className="two">
          <div>
            <Section title="Word cloud" sub="Most frequent words">
              <div className="card"><img className="wc" src={data.wordcloud[mode]} alt="Word cloud of the most frequent words" /></div>
            </Section>
          </div>
          <div>
            <Section title="Most common words" sub="Top 20, stop-words removed">
              <div className="card"><WordBars data={data.commonWords.map((w) => ({ ...w, label: withEmoji(w.label) }))} T={T} color={S[4]} /></div>
            </Section>
          </div>
        </div>
      </Group>

      <Group title="Emoji">
        <Section title="Emoji usage" sub="Frequency and share of the top five">
          {data.emoji.length === 0 ? (
            <div className="alert">No emojis were sent in the chat.</div>
          ) : (
            <div className="two">
              <Table columns={['Emoji', 'Count']} right={['Count']} rows={data.emoji.map((e) => [withEmoji(e.label), e.value])} />
              <div className="card"><EmojiPie data={data.emoji} T={T} /></div>
            </div>
          )}
        </Section>
      </Group>
    </div>
  )
}
