<script setup lang="ts">
import type { Category } from '@/types/api'

defineProps<{
  categories: Category[]
  activeSlug: string
  favoritesOnly: boolean
  participatingOnly: boolean
}>()

defineEmits<{ 'toggle-favorites': []; 'toggle-participating': [] }>()
</script>

<template>
  <nav class="category-chips" aria-label="Категории">
    <button
      type="button"
      class="chip chip--fav"
      :class="{ 'chip--active': favoritesOnly }"
      :aria-pressed="favoritesOnly ? 'true' : 'false'"
      data-testid="favorites-chip-button"
      @click="$emit('toggle-favorites')"
    >
      <svg
        class="chip-fav-ico"
        width="16"
        height="16"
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
      Избранное
    </button>

    <button
      type="button"
      class="chip chip--joined"
      :class="{ 'chip--active': participatingOnly }"
      :aria-pressed="participatingOnly ? 'true' : 'false'"
      data-testid="participating-chip-button"
      @click="$emit('toggle-participating')"
    >
      <svg
        class="chip-fav-ico"
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
        stroke-linejoin="round"
        aria-hidden="true"
      >
        <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
        <circle cx="9" cy="7" r="4" />
        <path d="m17 11 2 2 4-4" />
      </svg>
      Участвую
    </button>

    <RouterLink
      :to="{ path: '/', hash: '#catalog' }"
      class="chip chip--all"
      :class="{ 'chip--active': !activeSlug }"
      data-testid="all-categories-chip-link"
    >
      <span v-if="!activeSlug" class="cat-check" aria-hidden="true">
        <svg
          width="10"
          height="10"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="3"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <polyline points="20 6 9 17 4 12" />
        </svg>
      </span>
      Все категории
    </RouterLink>

    <RouterLink
      v-for="(category, index) in categories"
      :key="category.slug"
      :to="{ name: 'category', params: { slug: category.slug } }"
      class="chip"
      :class="{ 'chip--active': category.slug === activeSlug }"
      :data-testid="`category-chip-on-row-${index}-link`"
    >
      <span v-if="category.slug === activeSlug" class="cat-check" aria-hidden="true">
        <svg
          width="10"
          height="10"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="3"
          stroke-linecap="round"
          stroke-linejoin="round"
        >
          <polyline points="20 6 9 17 4 12" />
        </svg>
      </span>
      {{ category.name }}
    </RouterLink>
  </nav>
</template>
