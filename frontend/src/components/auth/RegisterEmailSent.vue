<script setup lang="ts">
import { onMounted, useTemplateRef } from 'vue'

defineProps<{
  email: string
}>()

const emit = defineEmits<{
  login: []
}>()

const title = useTemplateRef<HTMLElement>('title')

// Экран сменяет форму регистрации — уводим фокус с исчезнувшей кнопки.
onMounted(() => title.value?.focus())
</script>

<template>
  <div class="auth-success" data-testid="register-email-sent-state">
    <div class="auth-success-body">
      <h2 ref="title" class="auth-title" tabindex="-1">Проверьте почту</h2>
      <p class="auth-success-text">Создали аккаунт для</p>
      <p class="auth-success-email">{{ email }}</p>
      <p class="auth-success-note">Подтвердите email по ссылке из письма — она живёт 30 минут</p>
    </div>

    <div class="auth-success-actions">
      <button
        type="button"
        class="auth-submit"
        data-testid="register-email-sent-login-button"
        @click="emit('login')"
      >
        Перейти ко входу
      </button>
    </div>
  </div>
</template>
