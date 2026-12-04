<script setup lang="ts">
import { onMounted, onUnmounted, useTemplateRef } from 'vue'

import type { ViewMode } from '@/composables/useViewMode'

const search = defineModel<string>({ required: true })

defineProps<{ mode: ViewMode; favoritesOnly: boolean }>()
defineEmits<{
  search: []
  'update:mode': [value: ViewMode]
  'toggle-favorites': []
}>()

const filters = useTemplateRef<HTMLElement>('filters')

function onScroll(): void {
  const element = filters.value
  if (!element) return
  element.classList.toggle('is-sticky', element.getBoundingClientRect().top <= 0)
}

onMounted(() => {
  window.addEventListener('scroll', onScroll, { passive: true })
  onScroll()
})

onUnmounted(() => window.removeEventListener('scroll', onScroll))
</script>

<template>
  <div ref="filters" class="filters-section">
    <div class="search-row">
      <div class="search-bar">
        <input
          v-model="search"
          type="text"
          placeholder="Найти книжный клуб"
          class="search-input"
          aria-label="Найти книжный клуб"
          data-testid="catalog-search-input"
          @keydown.enter="$emit('search')"
        />
        <button
          type="button"
          class="base-btn base-btn--primary search-btn"
          aria-label="Найти"
          data-testid="catalog-search-button"
          @click="$emit('search')"
        >
          <svg
            class="search-icon"
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <circle cx="11" cy="11" r="8" />
            <path d="M21 21l-4.35-4.35" />
          </svg>
        </button>
      </div>

      <button
        type="button"
        class="favorites-toggle"
        :class="{ 'is-active': favoritesOnly }"
        :aria-label="favoritesOnly ? 'Показать все клубы' : 'Показать избранное'"
        :aria-pressed="favoritesOnly ? 'true' : 'false'"
        title="Избранное"
        data-testid="favorites-filter-button"
        @click="$emit('toggle-favorites')"
      >
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" />
        </svg>
      </button>

      <div class="view-toggle" role="group" aria-label="Вид карточек">
        <button
          type="button"
          class="view-toggle-btn"
          :class="{ active: mode === 'grid' }"
          :aria-pressed="mode === 'grid' ? 'true' : 'false'"
          aria-label="Блоки"
          data-testid="view-grid-button"
          @click="$emit('update:mode', 'grid')"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <rect x="3" y="3" width="7" height="7" rx="2" />
            <rect x="14" y="3" width="7" height="7" rx="2" />
            <rect x="3" y="14" width="7" height="7" rx="2" />
            <rect x="14" y="14" width="7" height="7" rx="2" />
          </svg>
        </button>
        <button
          type="button"
          class="view-toggle-btn"
          :class="{ active: mode === 'list' }"
          :aria-pressed="mode === 'list' ? 'true' : 'false'"
          aria-label="Длинные карточки"
          data-testid="view-list-button"
          @click="$emit('update:mode', 'list')"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
            <rect x="3" y="4" width="18" height="4" rx="2" />
            <rect x="3" y="10" width="18" height="4" rx="2" />
            <rect x="3" y="16" width="18" height="4" rx="2" />
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>
