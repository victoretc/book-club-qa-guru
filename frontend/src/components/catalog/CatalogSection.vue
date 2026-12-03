<script setup lang="ts">
import { computed, onMounted, shallowRef, watch } from 'vue'

import CatalogToolbar from '@/components/catalog/CatalogToolbar.vue'
import CategoryChips from '@/components/catalog/CategoryChips.vue'
import CategorySelect from '@/components/catalog/CategorySelect.vue'
import ClubCard from '@/components/catalog/ClubCard.vue'
import BreadcrumbsNav from '@/components/ui/BreadcrumbsNav.vue'
import ScrollTopButton from '@/components/ui/ScrollTopButton.vue'
import { useAuthModal } from '@/composables/useAuthModal'
import { useCatalogFilter } from '@/composables/useCatalogFilter'
import { useCategories } from '@/composables/useCategories'
import { useClubs } from '@/composables/useClubs'
import { useFavorites } from '@/composables/useFavorites'
import { useViewMode } from '@/composables/useViewMode'
import { useAuthStore } from '@/stores/auth'
import type { Crumb } from '@/types/ui'

const props = withDefaults(
  defineProps<{
    activeSlug?: string
    crumbs?: Crumb[]
    trailingSlash?: boolean
    hideScrollTop?: boolean
  }>(),
  {
    activeSlug: '',
    crumbs: () => [],
    trailingSlash: false,
    hideScrollTop: false,
  },
)

const search = shallowRef('')
const auth = useAuthStore()
const { open: openAuthModal } = useAuthModal()
const { mode, setMode } = useViewMode()
const {
  favoritesOnly,
  participatingOnly,
  toggleFavoritesOnly,
  setFavoritesOnly,
  toggleParticipatingOnly,
  setParticipatingOnly,
  consumeFavoritesFlag,
} = useCatalogFilter()
const { isFavorite } = useFavorites()
const { categories, load: loadCategories } = useCategories()

// Фильтр серверный: пока сессии нет, участвовать негде — не шлём запрос.
const participating = computed(() => participatingOnly.value && auth.isAuthenticated)

const { clubs, total, loading, error, reload } = useClubs({
  category: () => props.activeSlug || null,
  query: () => search.value,
  participating: () => participating.value,
})

const visibleClubs = computed(() =>
  favoritesOnly.value ? clubs.value.filter((club) => isFavorite(club.slug)) : clubs.value,
)

function onSearch(): void {
  void reload()
}

async function onToggleParticipating(): Promise<void> {
  if (!auth.loaded) await auth.load()
  if (!auth.isAuthenticated) {
    openAuthModal('login')
    return
  }
  toggleParticipatingOnly()
}

watch(
  () => auth.loaded && !auth.isAuthenticated,
  (loggedOut) => {
    if (loggedOut) setParticipatingOnly(false)
  },
)

onMounted(() => {
  void loadCategories()
  if (consumeFavoritesFlag()) setFavoritesOnly(true)
})
</script>

<template>
  <div class="clubs-page">
    <div class="clubs-content">
      <BreadcrumbsNav v-if="crumbs.length" :trail="crumbs" :trailing-slash="trailingSlash" />

      <CatalogToolbar v-model="search" :mode="mode" @search="onSearch" @update:mode="setMode" />

      <CategoryChips
        :categories="categories"
        :active-slug="activeSlug"
        :favorites-only="favoritesOnly"
        :participating-only="participating"
        @toggle-favorites="toggleFavoritesOnly"
        @toggle-participating="onToggleParticipating"
      />

      <div class="content-grid">
        <div class="clubs-column">
          <div
            v-if="error && !loading"
            class="no-results fav-empty catalog-error"
            role="alert"
            data-testid="catalog-error"
          >
            <p class="fav-empty-title">Не удалось загрузить клубы</p>
            <p class="fav-empty-text">{{ error }}</p>
            <button
              type="button"
              class="fav-empty-link catalog-retry"
              data-testid="catalog-retry-button"
              @click="reload"
            >
              Попробовать снова
            </button>
          </div>

          <div
            v-else-if="visibleClubs.length"
            class="clubs-list"
            data-testid="catalog-list"
            :class="{ 'clubs-list--grid': mode === 'grid', 'clubs-list--loading': loading }"
            :aria-busy="loading ? 'true' : 'false'"
          >
            <ClubCard
              v-for="(club, index) in visibleClubs"
              :key="club.slug"
              :club="club"
              :index="index"
              :grid="mode === 'grid'"
            />
          </div>

          <div
            v-else-if="(favoritesOnly || participating) && !loading"
            class="no-results fav-empty"
            :data-testid="favoritesOnly ? 'catalog-favorites-empty' : 'catalog-participating-empty'"
          >
            <template v-if="favoritesOnly">
              <p class="fav-empty-title">В избранном пока пусто</p>
              <p class="fav-empty-text">
                Нажми на закладку в карточке клуба — он останется здесь.
              </p>
            </template>
            <template v-else>
              <p class="fav-empty-title">Вы пока нигде не участвуете</p>
              <p class="fav-empty-text">
                Откройте клуб и нажмите «Присоединиться» — он появится здесь.
              </p>
            </template>
          </div>

          <div v-else-if="!loading" class="no-results" data-testid="catalog-empty">
            <img src="/not-found.png" alt="Ничего не найдено" class="not-found-img">
          </div>

          <ScrollTopButton v-if="!hideScrollTop" />
        </div>

        <aside class="sidebar category-sidebar">
          <CategorySelect
            v-if="categories.length"
            :categories="categories"
            :active-slug="activeSlug"
            :count="total"
          />
          <div v-else class="sidebar-empty" data-testid="catalog-categories-empty">Категории появятся позже</div>

          <label class="fav-checkbox">
            <input
              type="checkbox"
              class="fav-checkbox-input"
              data-testid="favorites-filter-checkbox"
              :checked="favoritesOnly"
              @change="toggleFavoritesOnly"
            >
            <span class="fav-checkbox-box">
              <svg
                width="12"
                height="12"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="3"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <polyline points="20 6 9 17 4 12" />
              </svg>
            </span>
            <span class="fav-checkbox-label">Избранное</span>
          </label>

          <label class="fav-checkbox fav-checkbox--participating">
            <input
              type="checkbox"
              class="fav-checkbox-input"
              data-testid="participating-filter-checkbox"
              :checked="participating"
              @change="onToggleParticipating"
            >
            <span class="fav-checkbox-box">
              <svg
                width="12"
                height="12"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="3"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <polyline points="20 6 9 17 4 12" />
              </svg>
            </span>
            <span class="fav-checkbox-label">Участвую</span>
          </label>
        </aside>
      </div>
    </div>
  </div>
</template>

<style scoped>
.catalog-error {
  align-items: center;
}

.catalog-retry {
  margin-top: 12px;
  padding: 0;
  border: none;
  background: none;
  font-family: var(--font-body);
  font-size: 15px;
  font-weight: 500;
  color: var(--color-brand);
  text-decoration: underline;
  text-underline-offset: 2px;
  cursor: pointer;
}

@media (hover: hover) and (pointer: fine) {
  .catalog-retry:hover {
    text-decoration: none;
  }
}

.clubs-list--loading {
  opacity: 0.55;
  transition: opacity 150ms ease-out;
}
</style>
