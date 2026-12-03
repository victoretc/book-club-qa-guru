<script setup lang="ts">
import { watch } from 'vue'
import { useRouter } from 'vue-router'

import { useClubFormModal } from '@/composables/useClubFormModal'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const { open } = useClubFormModal()

// После OIDC-редиректа бэкенд возвращает на главную, а не на страницу,
// где пользователь нажал «Добавить книгу». Возвращаем его туда сами.
watch(
  () => auth.loaded && auth.isAuthenticated,
  async (ready) => {
    if (!ready) return

    const target = auth.consumeReturnTo()
    await router.isReady()

    const onLoginPage = router.currentRoute.value.name === 'login'
    if (!target && !onLoginPage) return

    const path = target?.path ?? '/'
    if (router.currentRoute.value.fullPath !== path) {
      await router.replace(path)
    }
    if (target?.action === 'add-club') open()
  },
  { immediate: true },
)
</script>

<template>
  <RouterView />
</template>
