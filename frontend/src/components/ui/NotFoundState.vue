<script setup lang="ts">
withDefaults(
  defineProps<{
    title?: string
    text?: string
  }>(),
  {
    title: 'Страница не найдена',
    text: 'Похоже, такой страницы не существует или она была перемещена.',
  },
)
</script>

<template>
  <div class="not-found" data-testid="not-found-state">
    <h1 class="not-found-title">{{ title }}</h1>
    <p class="not-found-text">{{ text }}</p>
    <img src="/not-found.png" alt="" class="not-found-img" width="996" height="1068" />
    <RouterLink
      :to="{ path: '/' }"
      class="base-btn base-btn--primary"
      data-testid="not-found-home-link"
      >На главную</RouterLink
    >
  </div>
</template>
