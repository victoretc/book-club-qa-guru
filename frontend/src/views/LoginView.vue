<script setup lang="ts">
import LoginPanel from '@/components/auth/LoginPanel.vue'
import SiteLayout from '@/components/site/SiteLayout.vue'
import { useDocumentTitle } from '@/composables/useDocumentTitle'

useDocumentTitle(() => 'Вход или регистрация')
</script>

<template>
  <SiteLayout auth>
    <LoginPanel />
  </SiteLayout>
</template>
