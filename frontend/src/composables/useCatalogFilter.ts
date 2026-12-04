import { readonly, shallowRef } from 'vue'

import { holdCatalogHeight } from '@/utils/catalogScroll'

const FAV_FLAG = 'book_club_fav_open'

const favoritesOnly = shallowRef(false)
const participatingOnly = shallowRef(false)

export function useCatalogFilter() {
  function toggleFavoritesOnly(): void {
    if (!favoritesOnly.value) holdCatalogHeight()
    favoritesOnly.value = !favoritesOnly.value
  }

  function setFavoritesOnly(value: boolean): void {
    favoritesOnly.value = value
  }

  function toggleParticipatingOnly(): void {
    if (!participatingOnly.value) holdCatalogHeight()
    participatingOnly.value = !participatingOnly.value
  }

  function setParticipatingOnly(value: boolean): void {
    participatingOnly.value = value
  }

  function consumeFavoritesFlag(): boolean {
    try {
      const requested = sessionStorage.getItem(FAV_FLAG) === '1'
      sessionStorage.removeItem(FAV_FLAG)
      return requested
    } catch {
      return false
    }
  }

  function requestFavoritesOnCatalog(): void {
    try {
      sessionStorage.setItem(FAV_FLAG, '1')
    } catch {
      // Флаг не сохранится — каталог откроется без фильтра.
    }
  }

  return {
    favoritesOnly: readonly(favoritesOnly),
    participatingOnly: readonly(participatingOnly),
    toggleFavoritesOnly,
    setFavoritesOnly,
    toggleParticipatingOnly,
    setParticipatingOnly,
    consumeFavoritesFlag,
    requestFavoritesOnCatalog,
  }
}
