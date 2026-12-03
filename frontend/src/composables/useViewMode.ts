import { readonly, shallowRef } from 'vue'

export type ViewMode = 'grid' | 'list'

const STORAGE_KEY = 'clubs-view-mode'

function read(): ViewMode {
  try {
    return localStorage.getItem(STORAGE_KEY) === 'grid' ? 'grid' : 'list'
  } catch {
    return 'list'
  }
}

const mode = shallowRef<ViewMode>(read())

export function useViewMode() {
  function setMode(next: ViewMode): void {
    mode.value = next
    try {
      localStorage.setItem(STORAGE_KEY, next)
    } catch {
      // Режим не сохранится — на текущую сессию этого достаточно.
    }
  }

  return { mode: readonly(mode), setMode }
}
