<script setup>
import { ref } from 'vue'
import MainMenu from './views/MainMenu.vue'
import GameView from './views/GameView.vue'
import { api } from './api'

const gameStarted = ref(false)
const user = ref(''), password = ref(''), signed = ref(false), message = ref(''), start = ref(0), top = ref([])

async function run(action) {
  try {
    message.value = ''
    if (action === 'logout') { await api('/api/auth/logout', 'POST'); signed.value = false; start.value = 0; return }
    await api(`/api/auth/${action}`, 'POST', { username: user.value, password: password.value })
    signed.value = true
    start.value = Math.min((await api('/api/progress')).level, 3)
    top.value = await api('/api/leaderboard')
  } catch (e) { message.value = e.message }
}
</script>

<template>
  <GameView v-if="gameStarted" :start="start" :signed="signed" @saved="start = Math.min($event, 3)" @exit="gameStarted = false" />
  <template v-else>
    <MainMenu @start-game="gameStarted = true" />
    <aside class="auth">
      <template v-if="!signed">
        <input v-model="user" placeholder="login" /> <input v-model="password" type="password" placeholder="password (8+)" />
        <button @click="run('login')">Login</button> <button @click="run('register')">Register</button>
      </template>
      <template v-else>
        <span>{{ user }} · level {{ start + 1 }}</span> <button @click="run('logout')">Logout</button>
        <div v-for="r in top" :key="r.username">{{ r.username }}: {{ r.score }}</div>
      </template>
      <p>{{ message }}</p>
    </aside>
  </template>
</template>

<style scoped>
.auth { position: fixed; right: 12px; bottom: 12px; max-width: 220px; padding: 10px; background: #101523e6; color: #e5e0e9; z-index: 5; }
.auth input { width: 100%; margin-bottom: 4px; }
</style>
