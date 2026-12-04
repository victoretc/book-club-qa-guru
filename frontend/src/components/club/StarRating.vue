<script setup lang="ts">
import { computed } from 'vue'

import StarIcon from '@/components/club/StarIcon.vue'

const props = withDefaults(
  defineProps<{
    rating: number
    size?: number
    label?: string
  }>(),
  { size: 16, label: undefined },
)

const stars = computed(() =>
  Array.from({ length: 5 }, (_, index) => {
    const fill = Math.min(1, Math.max(0, props.rating - index))
    return { index, fill }
  }),
)
</script>

<template>
  <span
    class="star-rating"
    :role="label ? 'img' : undefined"
    :aria-label="label"
    :aria-hidden="label ? undefined : 'true'"
  >
    <span
      v-for="star in stars"
      :key="star.index"
      class="star"
      :style="{ width: `${size}px`, height: `${size}px` }"
    >
      <StarIcon class="star-empty" :size="size" />
      <span v-if="star.fill > 0" class="star-fill" :style="{ width: `${star.fill * 100}%` }">
        <StarIcon :size="size" filled />
      </span>
    </span>
  </span>
</template>

<style scoped>
.star-rating {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  line-height: 0;
}

.star {
  position: relative;
  display: inline-flex;
  flex-shrink: 0;
}

.star-empty {
  display: block;
  color: var(--color-brand);
  opacity: 0.4;
}

.star-fill {
  position: absolute;
  inset: 0 auto 0 0;
  display: block;
  overflow: hidden;
  color: var(--color-brand);
}

.star-fill :deep(svg) {
  display: block;
}
</style>
