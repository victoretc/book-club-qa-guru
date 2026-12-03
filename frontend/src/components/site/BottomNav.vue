<script setup lang="ts">
import { computed, onMounted, onUnmounted, shallowRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthGate } from '@/composables/useAuthGate'
import { useCatalogFilter } from '@/composables/useCatalogFilter'
import { useClubFormModal } from '@/composables/useClubFormModal'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const { favoritesOnly, toggleFavoritesOnly, requestFavoritesOnCatalog } = useCatalogFilter()
const { open } = useClubFormModal()
const { requireAuth } = useAuthGate()
const auth = useAuthStore()

function openForm(): void {
  void requireAuth().then((allowed) => {
    if (allowed) open()
  })
}

const visible = shallowRef(false)

const hasCatalog = computed(() => ['home', 'category'].includes(String(route.name)))

let observer: IntersectionObserver | null = null

function onFavoritesClick(): void {
  if (hasCatalog.value) {
    toggleFavoritesOnly()
    return
  }
  requestFavoritesOnCatalog()
  void router.push({ path: '/', hash: '#catalog' })
}

onMounted(() => {
  const header = document.querySelector('.header')
  if (!header || !('IntersectionObserver' in window)) {
    visible.value = true
    return
  }

  observer = new IntersectionObserver((entries) => {
    const entry = entries[0]
    visible.value = entry ? !entry.isIntersecting : true
  })
  observer.observe(header)
})

onUnmounted(() => observer?.disconnect())
</script>

<template>
  <div
    v-if="visible"
    class="bnav"
    role="navigation"
    aria-label="Быстрая навигация"
    data-testid="bottom-nav"
  >
    <div class="bnav-bar">
      <RouterLink
        :to="{ path: '/', hash: '#catalog' }"
        class="bnav-btn"
        aria-label="Клубы"
        data-tip="Клубы"
        data-testid="bottom-nav-catalog-link"
      >
        <svg
          width="22"
          height="22"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20" />
        </svg>
      </RouterLink>
      <button
        type="button"
        class="bnav-btn"
        :aria-pressed="favoritesOnly ? 'true' : 'false'"
        aria-label="Избранное"
        data-tip="Избранное"
        data-testid="bottom-nav-favorites-button"
        @click="onFavoritesClick"
      >
        <svg
          width="22"
          height="22"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" />
        </svg>
      </button>
      <button
        type="button"
        class="bnav-btn"
        aria-label="Добавить книгу"
        data-tip="Добавить книгу"
        data-testid="bottom-nav-add-book-button"
        @click="openForm"
      >
        <svg
          width="22"
          height="22"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M5 12h14" />
          <path d="M12 5v14" />
        </svg>
      </button>
      <RouterLink
        v-if="auth.loaded && auth.isAuthenticated"
        :to="{ name: 'profile' }"
        class="bnav-btn"
        aria-label="Профиль"
        data-tip="Профиль"
        data-testid="bottom-nav-profile-link"
      >
        <svg
          width="22"
          height="22"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2" />
          <circle cx="12" cy="7" r="4" />
        </svg>
      </RouterLink>
    </div>
  </div>
</template>
