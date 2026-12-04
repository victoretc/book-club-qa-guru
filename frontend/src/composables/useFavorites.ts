import { readonly, shallowRef } from 'vue'

const STORAGE_KEY = 'book_club_favorites'

function read(): string[] {
  try {
    const parsed: unknown = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '[]')
    return Array.isArray(parsed)
      ? parsed.filter((item): item is string => typeof item === 'string')
      : []
  } catch {
    return []
  }
}

function persist(items: string[]): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(items))
  } catch {
    // Приватный режим: избранное живёт до перезагрузки.
  }
}

const favorites = shallowRef<string[]>(read())

export function useFavorites() {
  function isFavorite(slug: string): boolean {
    return favorites.value.includes(slug)
  }

  function toggleFavorite(slug: string): boolean {
    const wasFavorite = isFavorite(slug)
    favorites.value = wasFavorite
      ? favorites.value.filter((item) => item !== slug)
      : [...favorites.value, slug]
    persist(favorites.value)
    return !wasFavorite
  }

  return {
    favorites: readonly(favorites),
    isFavorite,
    toggleFavorite,
  }
}
