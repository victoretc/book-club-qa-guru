<script setup lang="ts">
import { shallowRef, watch } from 'vue'

const props = withDefaults(
  defineProps<{
    src?: string | null
    initials: string
    size?: 'sm' | 'md' | 'lg'
  }>(),
  { src: null, size: 'lg' },
)

const failed = shallowRef(false)

watch(
  () => props.src,
  () => {
    failed.value = false
  },
)
</script>

<template>
  <span class="user-avatar" :class="`user-avatar--${size}`" aria-hidden="true">
    <img
      v-if="src && !failed"
      class="user-avatar__image"
      :src="src"
      alt=""
      decoding="async"
      @error="failed = true"
    />
    <span v-else class="user-avatar__fallback">{{ initials }}</span>
  </span>
</template>

<style scoped>
.user-avatar {
  position: relative;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  overflow: hidden;
  background: var(--user-avatar-bg, var(--color-yellow));
  color: var(--user-avatar-color, var(--color-ink));
  font-family: var(--font-heading);
  font-weight: 500;
  line-height: 1;
}

.user-avatar--sm {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  font-size: 13px;
  font-weight: 600;
}

.user-avatar--lg {
  width: 84px;
  height: 84px;
  border-radius: 20px;
  font-size: 34px;
}

.user-avatar--md {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  font-size: 19px;
}

.user-avatar__image {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
  /* Обводка — чистый чёрный с прозрачностью, иначе на краю фото
     появляется цветной ореол от акцентного цвета. Радиус наследуем от
     плитки: иначе обводка рисуется квадратом и на скруглённых углах
     обрывается — выглядит как сломанная рамка. */
  border-radius: inherit;
  outline: 1px solid oklch(0 0 0 / 0.1);
  outline-offset: -1px;
}

.user-avatar__fallback {
  /* Шрифт заголовков отдаёт под выносные больше места, чем под заглавные,
     поэтому без компенсации буква висит выше центра плитки. */
  padding-top: 0.2em;
  text-transform: uppercase;
}

@media (prefers-color-scheme: dark) {
  .user-avatar__image {
    outline-color: oklch(1 0 0 / 0.1);
  }
}

@media (max-width: 720px) {
  .user-avatar--lg {
    width: 72px;
    height: 72px;
    border-radius: 18px;
    font-size: 30px;
  }
}

@media (max-width: 600px) {
  .user-avatar--md {
    width: 44px;
    height: 44px;
    border-radius: 11px;
    font-size: 18px;
  }
}

@media (max-width: 480px) {
  .user-avatar--lg {
    width: 64px;
    height: 64px;
    border-radius: 16px;
    font-size: 26px;
  }
}
</style>
