const GRID_SELECTOR = '.content-grid'

function catalogGrid(): HTMLElement | null {
  return document.querySelector<HTMLElement>(GRID_SELECTOR)
}

// Схлопывание списка укорачивает документ, и браузер прижимает скролл к
// новому краю — страница «прыгает» вверх. Фиксируем высоту сетки заранее,
// пока карточки ещё в потоке.
export function holdCatalogHeight(): void {
  const grid = catalogGrid()
  if (!grid || grid.style.minHeight) return
  grid.style.minHeight = `${grid.offsetHeight}px`
}

export function releaseCatalogHeight(): void {
  const grid = catalogGrid()
  if (!grid || !grid.style.minHeight) return
  const held = grid.offsetHeight
  // Высоту контента считаем по колонкам: align-items: start не даёт
  // minHeight растягивать детей, поэтому их высота — настоящая.
  const content = Math.max(
    0,
    ...Array.from(grid.children, (child) => (child as HTMLElement).offsetHeight),
  )
  // Отпускаем, только если после схлопывания текущая прокрутка не выйдет за
  // новый низ документа. Иначе браузер прижмёт скролл к краю — тот же прыжок,
  // от которого высоту и держали (например, пока идёт запрос поиска).
  const pageWithoutHold = document.documentElement.scrollHeight - held + content
  const maxScroll = Math.max(pageWithoutHold - window.innerHeight, 0)
  if (window.scrollY <= maxScroll) grid.style.minHeight = ''
}

// Пустое состояние могло остаться выше экрана — подтягиваем его в кадр,
// чтобы пользователь не смотрел на пустое место.
export function revealCatalogEmpty(testId: string): void {
  const empty = document.querySelector<HTMLElement>(`[data-testid="${testId}"]`)
  if (!empty) return
  const rect = empty.getBoundingClientRect()
  if (rect.top >= 0 && rect.bottom <= window.innerHeight) return
  window.scrollTo({ top: Math.max(rect.top + window.scrollY - 96, 0), behavior: 'smooth' })
}
