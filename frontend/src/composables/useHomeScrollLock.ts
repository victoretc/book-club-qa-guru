import { onMounted, onUnmounted } from 'vue'

export function useHomeScrollLock() {
  let catalog: HTMLElement | null = null
  let threshold = 0
  let engaged = false
  let interacted = false
  let lastY = window.scrollY
  let lastTouchY: number | null = null
  let lastGestureAt = 0
  let gestureUp = false

  function measure(): void {
    if (!catalog) return
    threshold = catalog.getBoundingClientRect().top + window.scrollY
  }

  function holds(delta: number): boolean {
    if (!engaged || delta >= 0) return false
    if (window.scrollY < threshold) return false
    if (window.scrollY + delta >= threshold) return false
    if (window.scrollY > threshold) window.scrollTo(0, threshold)
    return true
  }

  function markInteraction(): void {
    interacted = true
  }

  function onLoad(): void {
    measure()
    lastY = window.scrollY
  }

  function onScroll(): void {
    let y = window.scrollY
    if (!engaged && interacted && lastY < threshold && y >= threshold) {
      engaged = true
    }
    if (
      engaged &&
      gestureUp &&
      y < threshold &&
      lastY >= threshold &&
      Date.now() - lastGestureAt < 150
    ) {
      window.scrollTo(0, threshold)
      y = threshold
    }
    lastY = y
  }

  function onWheel(event: WheelEvent): void {
    interacted = true
    let delta = event.deltaY
    if (event.deltaMode === 1) delta *= 16
    else if (event.deltaMode === 2) delta *= window.innerHeight
    gestureUp = delta < 0
    lastGestureAt = Date.now()
    if (holds(delta)) event.preventDefault()
  }

  function onTouchStart(event: TouchEvent): void {
    interacted = true
    lastTouchY = event.touches.length ? (event.touches[0]?.clientY ?? null) : null
  }

  function onTouchMove(event: TouchEvent): void {
    const touch = event.touches[0]
    if (!touch) return
    const y = touch.clientY
    const prev = lastTouchY
    lastTouchY = y
    if (prev === null || event.touches.length > 1) return
    const delta = prev - y
    gestureUp = delta > 0
    lastGestureAt = Date.now()
    if (holds(delta)) event.preventDefault()
  }

  function onTouchEnd(event: TouchEvent): void {
    if (!event.touches.length) lastTouchY = null
  }

  onMounted(() => {
    catalog = document.getElementById('catalog')
    if (!catalog) return

    measure()
    lastY = window.scrollY

    window.addEventListener('resize', measure)
    window.addEventListener('load', onLoad)
    window.addEventListener('keydown', markInteraction, { passive: true })
    window.addEventListener('pointerdown', markInteraction, { passive: true })
    window.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('wheel', onWheel, { passive: false })
    window.addEventListener('touchstart', onTouchStart, { passive: true })
    window.addEventListener('touchmove', onTouchMove, { passive: false })
    window.addEventListener('touchend', onTouchEnd, { passive: true })
    window.addEventListener('touchcancel', onTouchEnd, { passive: true })

    document.fonts?.ready.then(measure).catch(() => undefined)
  })

  onUnmounted(() => {
    window.removeEventListener('resize', measure)
    window.removeEventListener('load', onLoad)
    window.removeEventListener('keydown', markInteraction)
    window.removeEventListener('pointerdown', markInteraction)
    window.removeEventListener('scroll', onScroll)
    window.removeEventListener('wheel', onWheel)
    window.removeEventListener('touchstart', onTouchStart)
    window.removeEventListener('touchmove', onTouchMove)
    window.removeEventListener('touchend', onTouchEnd)
    window.removeEventListener('touchcancel', onTouchEnd)
  })
}
