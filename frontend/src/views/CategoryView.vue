<script setup lang="ts">
import { computed, onMounted } from 'vue'

import CatalogSection from '@/components/catalog/CatalogSection.vue'
import SiteLayout from '@/components/site/SiteLayout.vue'
import { useCategories } from '@/composables/useCategories'
import { useDocumentTitle } from '@/composables/useDocumentTitle'
import type { Crumb } from '@/types/ui'

const props = defineProps<{ slug: string }>()

const { categories, load } = useCategories()

onMounted(load)

const categoryName = computed(
  () => categories.value.find((category) => category.slug === props.slug)?.name ?? props.slug,
)

useDocumentTitle(() => categoryName.value)

const crumbs = computed<Crumb[]>(() => [
  { label: 'Клубы', to: { path: '/', hash: '#catalog' } },
  { label: categoryName.value },
])
</script>

<template>
  <SiteLayout>
    <CatalogSection :active-slug="slug" :crumbs="crumbs" />
  </SiteLayout>
</template>
