<script setup lang="ts">
import { computed, onMounted } from 'vue'

import SiteLayout from '@/components/site/SiteLayout.vue'
import BreadcrumbsNav from '@/components/ui/BreadcrumbsNav.vue'
import { useCategories } from '@/composables/useCategories'
import { useDocumentTitle } from '@/composables/useDocumentTitle'
import type { Crumb } from '@/types/ui'

const { categories, loading, error, load } = useCategories()

useDocumentTitle(() => 'Категории')

onMounted(load)

const crumbs = computed<Crumb[]>(() => [
  { label: 'Клубы', to: { path: '/', hash: '#catalog' } },
  { label: 'Категории' },
])
</script>

<template>
  <SiteLayout>
    <div class="clubs-page">
      <div class="clubs-content">
        <BreadcrumbsNav :trail="crumbs" />

        <div class="sidebar categories-panel">
          <h1 class="sidebar-title" data-testid="categories-title-text">Категории</h1>

          <div v-if="categories.length" class="cat-list">
            <RouterLink
              v-for="(category, index) in categories"
              :key="category.slug"
              :to="{ name: 'category', params: { slug: category.slug } }"
              class="cat-item"
              :data-testid="`category-on-row-${index}-link`"
            >
              <span class="cat-name">{{ category.name }}</span>
            </RouterLink>
          </div>

          <p
            v-else-if="error"
            class="sidebar-empty"
            role="alert"
            data-testid="categories-error-text"
          >
            {{ error }}
          </p>
          <p v-else-if="loading" class="sidebar-empty" data-testid="categories-loading-text">
            Загружаем категории…
          </p>
          <p v-else class="sidebar-empty" data-testid="categories-empty-text">
            Категории появятся позже
          </p>
        </div>
      </div>
    </div>
  </SiteLayout>
</template>

<style scoped>
.categories-panel {
  max-width: 704px;
}
</style>
