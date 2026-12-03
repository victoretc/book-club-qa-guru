<script setup lang="ts">
import SiteLayout from '@/components/site/SiteLayout.vue'
import NotFoundState from '@/components/ui/NotFoundState.vue'
import { useDocumentTitle } from '@/composables/useDocumentTitle'

useDocumentTitle(() => 'Страница не найдена')
</script>

<template>
  <SiteLayout>
    <NotFoundState />
  </SiteLayout>
</template>
