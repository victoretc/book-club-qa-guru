<script setup lang="ts">
import { computed } from 'vue'

import { useFavorites } from '@/composables/useFavorites'
import { useToast } from '@/composables/useToast'
import type { Club } from '@/types/api'
import { membersLabel, membersVerb } from '@/utils/plural'

const props = defineProps<{ club: Club; grid?: boolean; index: number }>()

const AVATAR_COLORS = [
  { bg: '#E6E4FF', text: '#4A46C7' },
  { bg: '#DFF3E7', text: '#2E8B57' },
  { bg: '#FFECDD', text: '#C96A33' },
  { bg: '#F2E9FF', text: '#7A5CBB' },
  { bg: '#DEF2F4', text: '#2E8B8F' },
  { bg: '#FDE8EF', text: '#D15C8A' },
]
const AVATAR_FALLBACK = { bg: '#E6E4FF', text: '#4A46C7' }

const { isFavorite, toggleFavorite } = useFavorites()
const { show } = useToast()

const favorite = computed(() => isFavorite(props.club.slug))
const isAuthor = computed(() => props.club.club_type === 'author')
const members = computed(() => props.club.members_count)
const avatars = computed(() =>
  props.club.member_names.slice(0, 3).map((name, index) => ({
    letter: name.slice(0, 1).toUpperCase(),
    color: AVATAR_COLORS[index % AVATAR_COLORS.length] ?? AVATAR_FALLBACK,
  })),
)

const cardTitle = computed(() =>
  isAuthor.value ? props.club.title : props.club.book_title,
)

function onFavoriteClick(): void {
  const added = toggleFavorite(props.club.slug)
  show(added ? 'Клуб добавлен в избранное' : 'Клуб убран из избранного')
}
</script>

<template>
  <div class="club-card-wrap" :data-type="club.club_type || 'book'">
    <RouterLink
      class="club-card"
      :class="{ 'club-card--grid': grid }"
      :to="{ name: 'club', params: { slug: club.slug } }"
      :data-testid="`club-card-on-row-${index}-link`"
    >
      <div class="card-header">
        <h3 class="card-title" :data-testid="`club-title-on-row-${index}-text`">
          {{ cardTitle }}
          <span v-if="!isAuthor && club.publication_year" class="title-year">
            &lt;{{ club.publication_year }}&gt;
          </span>
        </h3>
      </div>

      <p class="card-desc">{{ club.description }}</p>

      <div class="card-footer">
        <div class="card-members">
          <div v-if="avatars.length" class="member-avatars">
            <span
              v-for="(avatar, index) in avatars"
              :key="index"
              class="member-avatar"
              :style="{ backgroundColor: avatar.color.bg, color: avatar.color.text }"
            >
              {{ avatar.letter }}
            </span>
          </div>
          <span class="member-count">
            {{ members }} {{ membersLabel(members) }} уже {{ membersVerb(members) }}
          </span>
        </div>

        <span class="card-arrow" aria-hidden="true">
          <svg
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M5 12h14M13 5l7 7-7 7" />
          </svg>
        </span>
      </div>
    </RouterLink>

    <button
      type="button"
      class="card-fav"
      :aria-pressed="favorite ? 'true' : 'false'"
      :aria-label="favorite ? 'Убрать клуб из избранного' : 'Добавить клуб в избранное'"
      :data-testid="`favorite-on-row-${index}-button`"
      @click.prevent.stop="onFavoriteClick"
    >
      <svg
        width="20"
        height="20"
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
  </div>
</template>
