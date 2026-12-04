<script setup lang="ts">
import { computed, nextTick, onMounted, shallowRef, watch } from 'vue'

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
import { holdCatalogHeight, releaseCatalogHeight, revealCatalogEmpty } from '@/utils/catalogScroll'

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
// После выключения «Участвую» список ещё показывает старые (отфильтрованные)
// клубы до ответа сервера — высоту сетки до этого момента не отпускаем.
const awaitingList = shallowRef(false)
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

const { clubs, total, loading, error, initialized, reload } = useClubs({
  category: () => props.activeSlug || null,
  query: () => search.value,
  participating: () => participating.value,
})

const visibleClubs = computed(() =>
  favoritesOnly.value ? clubs.value.filter((club) => isFavorite(club.slug)) : clubs.value,
)

// 404-картинка — только для пустого результата поиска, не для пустого
// каталога и не на время смены фильтра.
const showNotFound = computed(
  () =>
    initialized.value &&
    !loading.value &&
    !awaitingList.value &&
    search.value.trim() !== '' &&
    !favoritesOnly.value &&
    !participating.value,
)

// Высоту сетки держим на каждое изменение запроса: список схлопнется только
// после ответа сервера, и мерить к этому моменту будет уже нечего. Иначе
// документ укорачивается под курсором и браузер прижимает скролл к краю.
watch(search, () => holdCatalogHeight())

// Пустой результат мог остаться выше экрана — подтягиваем картинку в кадр.
watch(showNotFound, (shown) => {
  if (shown) void nextTick(() => revealCatalogEmpty('catalog-empty-state'))
})

function onSearch(): void {
  void reload()
}

async function onToggleParticipating(event?: Event): Promise<void> {
  const input = event?.target as HTMLInputElement | null
  // Нативный чекбокс переключается до обработчика — возвращаем ему состояние
  // фильтра, пока не подтверждено, что пользователь авторизован.
  if (!auth.isAuthenticated && input) input.checked = participating.value
  if (!auth.loaded) await auth.load()
  if (!auth.isAuthenticated) {
    if (input) input.checked = participating.value
    openAuthModal('login')
    return
  }
  const wasParticipating = participatingOnly.value
  toggleParticipatingOnly()
  if (wasParticipating) awaitingList.value = true
}

watch(loading, (now, before) => {
  if (before && !now) awaitingList.value = false
})

watch(
  () => auth.loaded && !auth.isAuthenticated,
  (loggedOut) => {
    if (!loggedOut) return
    if (participatingOnly.value) awaitingList.value = true
    setParticipatingOnly(false)
  },
)

// Пустое состояние показываем только по завершённой загрузке, иначе оно
// мелькает до прихода клубов. Если оно выше экрана — подтягиваем в кадр.
watch(
  () =>
    initialized.value &&
    !loading.value &&
    !error.value &&
    favoritesOnly.value &&
    visibleClubs.value.length === 0,
  (empty) => {
    if (empty) void nextTick(() => revealCatalogEmpty('catalog-favorites-empty-state'))
  },
)

watch(
  () =>
    initialized.value &&
    !loading.value &&
    !error.value &&
    participating.value &&
    visibleClubs.value.length === 0,
  (empty) => {
    if (empty) void nextTick(() => revealCatalogEmpty('catalog-participating-empty-state'))
  },
)

// Высоту сетки держим, пока активен хоть один фильтр, и отпускаем только
// после того, как полный список вернулся с сервера. flush: 'post' — чтобы
// снять ограничение уже после отрисовки списка, иначе браузер успевает
// прижать скролл к промежуточной пустой сетке.
watch(
  () =>
    !favoritesOnly.value &&
    !participatingOnly.value &&
    !awaitingList.value &&
    !loading.value &&
    !error.value &&
    initialized.value,
  (idle) => {
    if (idle) releaseCatalogHeight()
  },
  { flush: 'post' },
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

      <CatalogToolbar
        v-model="search"
        :mode="mode"
        :favorites-only="favoritesOnly"
        @search="onSearch"
        @update:mode="setMode"
        @toggle-favorites="toggleFavoritesOnly"
      />

      <CategoryChips
        :categories="categories"
        :active-slug="activeSlug"
        :participating-only="participating"
        @toggle-participating="onToggleParticipating"
      />

      <div class="content-grid">
        <div class="clubs-column">
          <div
            v-if="error && !loading"
            class="no-results fav-empty catalog-error"
            role="alert"
            data-testid="catalog-error-state"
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
            :data-testid="
              favoritesOnly ? 'catalog-favorites-empty-state' : 'catalog-participating-empty-state'
            "
          >
            <template v-if="favoritesOnly">
              <p class="fav-empty-title">В избранном пока пусто</p>
              <p class="fav-empty-text">Нажми на закладку в карточке клуба — он останется здесь.</p>
            </template>
            <template v-else>
              <p class="fav-empty-title">Вы пока нигде не участвуете</p>
              <p class="fav-empty-text">
                Откройте клуб и нажмите «Присоединиться» — он появится здесь.
              </p>
            </template>
          </div>

          <div v-else-if="showNotFound" class="no-results" data-testid="catalog-empty-state">
            <img
              src="/not-found.png"
              alt="Ничего не найдено"
              class="not-found-img"
              width="996"
              height="1068"
            />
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
          <div v-else class="sidebar-empty" data-testid="catalog-categories-empty-text">
            Категории появятся позже
          </div>

          <label class="fav-checkbox fav-checkbox--participating">
            <input
              type="checkbox"
              class="fav-checkbox-input"
              data-testid="participating-filter-checkbox"
              :checked="participating"
              @change="onToggleParticipating"
            />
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
