<script setup lang="ts">
import { computed, onMounted, onUnmounted, shallowRef, useTemplateRef } from 'vue'

import type { Category } from '@/types/api'

const props = defineProps<{
  categories: Category[]
  activeSlug: string
  count: number
}>()

const open = shallowRef(false)
const wrap = useTemplateRef<HTMLElement>('wrap')

const currentName = computed(() => {
  if (!props.activeSlug) return 'все клубы'
  return (
    props.categories.find((category) => category.slug === props.activeSlug)?.name.toLowerCase() ??
    'все клубы'
  )
})

function setOpen(value: boolean): void {
  open.value = value
}

function onTriggerKeydown(event: KeyboardEvent): void {
  if (event.key === 'Enter' || event.key === ' ') {
    event.preventDefault()
    setOpen(!open.value)
  }
  if (event.key === 'Escape') setOpen(false)
}

function onDocumentClick(event: MouseEvent): void {
  if (!open.value) return
  if (wrap.value?.contains(event.target as Node)) return
  setOpen(false)
}

onMounted(() => document.addEventListener('click', onDocumentClick))
onUnmounted(() => document.removeEventListener('click', onDocumentClick))
</script>

<template>
  <div ref="wrap" class="sidebar-category-picker">
    <div class="category-select-wrap">
      <div
        class="resume-select category-select-trigger"
        :class="{ open }"
        role="button"
        tabindex="0"
        aria-haspopup="listbox"
        aria-controls="categoryDropdown"
        :aria-expanded="open ? 'true' : 'false'"
        data-testid="category-select-button"
        @click="setOpen(!open)"
        @keydown="onTriggerKeydown"
      >
        <span class="category-select-content">
          <span class="category-select-text">
            <span class="floating-label active">Категория</span>
            <span class="resume-select-value">
              <span class="category-select-name">{{ currentName }}</span>
            </span>
          </span>
          <span
            class="category-select-count vacancy-count"
            data-testid="category-select-count-text"
            >{{ count }}</span
          >
        </span>
      </div>

      <div
        id="categoryDropdown"
        class="sort-dropdown category-select-dropdown"
        :class="{ show: open }"
        role="listbox"
        :aria-hidden="open ? 'false' : 'true'"
      >
        <RouterLink
          :to="{ path: '/', hash: '#catalog' }"
          data-category="all"
          class="sort-option category-option"
          :class="{ selected: !activeSlug }"
          role="option"
          :aria-selected="!activeSlug ? 'true' : 'false'"
          data-testid="category-option-on-row-0-link"
          @click="setOpen(false)"
        >
          <span class="sort-option-text">все клубы</span>
        </RouterLink>
        <RouterLink
          v-for="(category, index) in categories"
          :key="category.slug"
          :to="{ name: 'category', params: { slug: category.slug } }"
          :data-category="category.slug"
          class="sort-option category-option"
          :class="{ selected: category.slug === activeSlug }"
          role="option"
          :aria-selected="category.slug === activeSlug ? 'true' : 'false'"
          :data-testid="`category-option-on-row-${index + 1}-link`"
          @click="setOpen(false)"
        >
          <span class="sort-option-text">{{ category.name.toLowerCase() }}</span>
        </RouterLink>
      </div>
    </div>
  </div>
</template>
