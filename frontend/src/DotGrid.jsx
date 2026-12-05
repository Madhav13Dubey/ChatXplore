import { useEffect, useRef } from 'react'

// Interactive dot-grid background (React Bits "Dot Grid" style). Dots near the pointer grow and take the accent colour.
export default function DotGrid({ active }) {
  const ref = useRef(null)
  useEffect(() => {
    const cv = ref.current
    const cx = cv.getContext('2d')
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
    const dpr = window.devicePixelRatio || 1
    let boxes = [], tick = 0
    let W, H, mx = -999, my = -999, raf, timer
    const size = () => { W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0) }
    const move = (e) => { mx = e.clientX; my = e.clientY }
    const frame = () => {
      const cs = getComputedStyle(document.documentElement)
      const dot = cs.getPropertyValue('--dot').trim(), hot = cs.getPropertyValue('--dot-hot').trim()
      // text rects (refreshed ~4x/sec): dots behind copy stay faint so text remains readable
      if (tick++ % 15 === 0) boxes = [...document.querySelectorAll('h1,h2,p,li,.page-sub,.eyebrow')]
        .map((el) => el.getBoundingClientRect()).filter((r) => r.width && r.bottom > 0 && r.top < H)
      cx.clearRect(0, 0, W, H)
      for (let x = 16; x < W; x += 24) for (let y = 16; y < H; y += 24) {
        let k = reduce ? 0 : Math.max(0, 1 - Math.hypot(x - mx, y - my) / 120)
        const under = boxes.some((r) => x > r.left - 8 && x < r.right + 8 && y > r.top - 6 && y < r.bottom + 6)
        if (under) k = 0
        cx.beginPath(); cx.arc(x, y, 1.1 + k * 2.2, 0, 6.2832)
        cx.fillStyle = under ? `rgba(${dot},0.12)` : k > 0 ? `rgba(${hot},${0.25 + k * 0.45})` : `rgba(${dot},0.35)`
        cx.fill()
      }
      if (!reduce) raf = requestAnimationFrame(frame)
    }
    size(); addEventListener('resize', size); addEventListener('mousemove', move)
    frame(); if (reduce) timer = setInterval(frame, 1500)
    return () => { cancelAnimationFrame(raf); clearInterval(timer); removeEventListener('resize', size); removeEventListener('mousemove', move) }
  }, [])
  return <canvas ref={ref} className="dotgrid" style={{ opacity: active ? 1 : 0 }} aria-hidden="true" />
}
