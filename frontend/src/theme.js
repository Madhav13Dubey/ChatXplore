// One palette per mode. Applied to :root as CSS variables, and read directly by the SVG charts.
export const THEMES = {
  light: {
    bg: '#f6f7f9', surface: '#ffffff', surface2: '#f8f9fb', border: '#e4e7ec', border2: '#c4cad4',
    text: '#101828', muted: '#667085', accent: '#2b4a8b', fill: '#2b4a8b', 'fill-hover': '#223c72',
    grid: '#eef0f3', hover: '#f3f6fb', shadow: 'rgba(16,24,40,.07)', dot: '128,138,155', 'dot-hot': '43,74,139',
    series: ['#2b4a8b', '#3c8d93', '#b9822f', '#a8506a', '#4d8a5f'],
    heat: ['#f7fbff', '#c6dbef', '#6baed6', '#2171b5', '#08306b'], // Blues
  },
  dark: {
    bg: '#0d1117', surface: '#161b22', surface2: '#1c2230', border: '#2a313c', border2: '#3a4452',
    text: '#e6edf3', muted: '#8b949e', accent: '#7b9be6', fill: '#3f66c4', 'fill-hover': '#4f78d8',
    grid: '#232a35', hover: '#1d2431', shadow: 'rgba(0,0,0,.45)', dot: '139,148,158', 'dot-hot': '123,155,230',
    series: ['#7b9be6', '#4fb3b9', '#d9a441', '#d06f8a', '#6fb386'],
    heat: ['#0b0405', '#382a54', '#395d9c', '#3497a9', '#60ceac', '#def5e5'], // mako
  },
}

export function applyTheme(mode) {
  const t = THEMES[mode]
  const root = document.documentElement
  root.dataset.theme = mode
  Object.entries(t).forEach(([k, v]) => { if (typeof v === 'string') root.style.setProperty(`--${k}`, v) })
}

const mix = (a, b, f) => a.map((x, i) => Math.round(x + (b[i] - x) * f))
const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16))

// Interpolate a multi-stop ramp at position 0..1
export function ramp(stops, p) {
  const s = stops.map(rgb)
  const x = Math.min(Math.max(p, 0), 1) * (s.length - 1)
  const i = Math.min(Math.floor(x), s.length - 2)
  const [r, g, b] = mix(s[i], s[i + 1], x - i)
  return `rgb(${r}, ${g}, ${b})`
}
