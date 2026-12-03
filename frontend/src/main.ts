import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth'
import './assets/css/main.css'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)

// Сессия в httpOnly-cookie проверяется один раз при загрузке приложения:
// шапка и гейт на добавление клуба дальше читают уже готовое состояние.
void useAuthStore(pinia).load()

app.mount('#app')
