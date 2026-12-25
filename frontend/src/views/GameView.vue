
<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { LEVELS, canMove as free } from '../levels'
import { api } from '../api'
import scareImage from '../assets/jumpscare-monster.png'

const props = defineProps({ start: { type: Number, default: 0 }, signed: Boolean })
const emit = defineEmits(['exit', 'saved'])
const level = ref(props.start)
const saveError = ref('')
let startedAt = Date.now()

const canvas = ref(null)
const collected = ref(0)
const won = ref(false)
const lost = ref(false)
const scareVisible = ref(false)

const health = ref(3)
const maxHealth = 3

let invulnerableUntil = 0

const tileSize = 32

let map = LEVELS[level.value].map

const player = {
  x: 64,
  y: 64,
  width: 18,
  height: 24,
  speed: 2.5
}

const enemy = {
  x: 550,
  y: 180,
  speed: 1.15,
  direction: 1,
  patrolStart: 480,
  patrolEnd: 650,
  chasing: false
}

const loadPages = () => LEVELS[level.value].pages.map(([c, r]) => ({ x: c * tileSize, y: r * tileSize, taken: false }))
let pages = loadPages()

const keys = {}
let animationId
let frame = 0

function canMove(x, y) {
  return free(map, x, y, player.width, player.height)
}

function updateEnemy() {
  if (won.value || lost.value) return

  const distance = Math.hypot(
    player.x - enemy.x,
    player.y - enemy.y
  )

  enemy.chasing = distance < 150

  if (enemy.chasing) {
    const dx = player.x - enemy.x
    const dy = player.y - enemy.y
    const length = Math.hypot(dx, dy) || 1

    const nextX = enemy.x + (dx / length) * enemy.speed
    const nextY = enemy.y + (dy / length) * enemy.speed

    if (canMove(nextX, nextY)) {
      enemy.x = nextX
      enemy.y = nextY
    } else {
      // Если путь заблокирован, пробуем двигаться по одной оси.
      if (canMove(nextX, enemy.y)) enemy.x = nextX
      if (canMove(enemy.x, nextY)) enemy.y = nextY
    }
  } else {
    enemy.x += enemy.speed * enemy.direction

    if (enemy.x >= enemy.patrolEnd) {
      enemy.direction = -1
    }

    if (enemy.x <= enemy.patrolStart) {
      enemy.direction = 1
    }
  }

 if (distance < 22 && Date.now() > invulnerableUntil) {
  triggerScare()

  health.value--
  invulnerableUntil = Date.now() + 1200

  if (health.value <= 0) {
    lost.value = true
  }
}
}

function update() {
  if (won.value || lost.value) return

  let dx = 0
  let dy = 0

  if (keys.ArrowUp || keys.w) dy -= 1
  if (keys.ArrowDown || keys.s) dy += 1
  if (keys.ArrowLeft || keys.a) dx -= 1
  if (keys.ArrowRight || keys.d) dx += 1

  if (dx !== 0 && dy !== 0) {
    dx *= 0.707
    dy *= 0.707
  }

  const nextX = player.x + dx * player.speed
  const nextY = player.y + dy * player.speed

  if (canMove(nextX, player.y)) player.x = nextX
  if (canMove(player.x, nextY)) player.y = nextY

  pages.forEach(page => {
    if (page.taken) return

    const distance = Math.hypot(
      player.x - page.x - 16,
      player.y - page.y - 16
    )

    if (distance < 23) {
      page.taken = true
      collected.value++
    }
  })

  const exitDistance = Math.hypot(
    player.x - 23 * tileSize - 16,
    player.y - 14 * tileSize - 16
  )

  if (exitDistance < 25 && collected.value === 3) {
    won.value = true
    save()
  }
}

function drawPlayer(ctx) {
  const x = Math.round(player.x)
  const y = Math.round(player.y)
  const moving = Object.values(keys).some(Boolean)
  const step = moving && Math.floor(frame / 8) % 2 === 0 ? 2 : 0

  // Shadow
  ctx.fillStyle = 'rgba(0,0,0,0.35)'
  ctx.fillRect(x - 11, y + 9, 22, 5)

  // Hair
  ctx.fillStyle = '#242331'
  ctx.fillRect(x - 8, y - 13, 16, 11)
  ctx.fillRect(x - 10, y - 8, 3, 7)

  // Face
  ctx.fillStyle = '#d9b6aa'
  ctx.fillRect(x - 6, y - 7, 12, 9)

  // Eyes
  ctx.fillStyle = '#292333'
  ctx.fillRect(x - 4, y - 3, 2, 2)
  ctx.fillRect(x + 3, y - 3, 2, 2)

  // Dark coat
  ctx.fillStyle = '#34384c'
  ctx.fillRect(x - 8, y + 2, 16, 12)

  // Coat detail
  ctx.fillStyle = '#a4a0b7'
  ctx.fillRect(x - 1, y + 4, 2, 7)

  // Legs
  ctx.fillStyle = '#202535'
  ctx.fillRect(x - 6, y + 14, 5, 7 - step)
  ctx.fillRect(x + 2, y + 14, 5, 7 + step)

}

function drawEnemy(ctx) {
  const x = Math.round(enemy.x)
  const y = Math.round(enemy.y)

  // Тень
  ctx.fillStyle = 'rgba(0, 0, 0, 0.45)'
  ctx.beginPath()
  ctx.ellipse(x, y + 10, 15, 6, 0, 0, Math.PI * 2)
  ctx.fill()

  // Тело существа
  ctx.fillStyle = '#171321'
  ctx.fillRect(x - 11, y - 12, 22, 24)

  // Голова
  ctx.fillStyle = '#292035'
  ctx.fillRect(x - 9, y - 16, 18, 12)

  // Светящиеся глаза
  ctx.fillStyle = enemy.chasing ? '#ff526e' : '#b99bd5'
  ctx.fillRect(x - 6, y - 10, 3, 3)
  ctx.fillRect(x + 3, y - 10, 3, 3)

  // Тёмные руки
  ctx.fillStyle = '#171321'
  ctx.fillRect(x - 16, y - 4, 5, 12)
  ctx.fillRect(x + 11, y - 4, 5, 12)
}

function draw() {
  const ctx = canvas.value?.getContext('2d')
  if (!ctx) return

  ctx.clearRect(0, 0, 800, 512)
  ctx.imageSmoothingEnabled = false

  // Floor
  for (let row = 0; row < map.length; row++) {
    for (let col = 0; col < map[row].length; col++) {
      const tile = map[row][col]
      const x = col * tileSize
      const y = row * tileSize

      ctx.fillStyle = (row + col) % 2 === 0 ? LEVELS[level.value].floor : '#303044'
      ctx.fillRect(x, y, tileSize, tileSize)

      if (tile === '#') {
        ctx.fillStyle = '#171d30'
        ctx.fillRect(x, y, tileSize, tileSize)
        ctx.fillStyle = '#42435a'
        ctx.fillRect(x + 2, y + 2, 28, 4)
      }

      if (tile === 'B') {
        ctx.fillStyle = LEVELS[level.value].block
        ctx.fillRect(x + 2, y + 3, 28, 26)
        ctx.fillStyle = '#a17b78'
        ctx.fillRect(x + 4, y + 5, 24, 3)
        ctx.fillStyle = '#25283b'
        ctx.fillRect(x + 5, y + 11, 5, 14)
        ctx.fillRect(x + 13, y + 11, 5, 14)
        ctx.fillRect(x + 21, y + 11, 5, 14)
      }

      if (tile === 'E') {
        ctx.fillStyle = collected.value === 3 ? '#c4a6ce' : '#51475d'
        ctx.fillRect(x + 5, y + 2, 22, 30)
        ctx.fillStyle = '#171b2c'
        ctx.fillRect(x + 9, y + 7, 14, 25)
        ctx.fillStyle = '#e5c7a1'
        ctx.fillRect(x + 19, y + 19, 2, 2)
      }
    }
  }

  // Collectible pages
  pages.forEach(page => {
    if (page.taken) return

    const x = page.x
    const y = page.y

    ctx.fillStyle = '#e7d8bd'
    ctx.fillRect(x + 10, y + 9, 13, 17)
    ctx.fillStyle = '#8f809d'
    ctx.fillRect(x + 13, y + 13, 7, 1)
    ctx.fillRect(x + 13, y + 17, 7, 1)
    ctx.fillRect(x + 13, y + 21, 5, 1)
  })

  drawPlayer(ctx)
  drawEnemy(ctx)
  frame++
}

function gameLoop() {
  update()
  updateEnemy()
  draw()
  animationId = requestAnimationFrame(gameLoop)
}

function handleKeyDown(event) {
  const key = event.code.startsWith('Key') ? event.code.slice(3).toLowerCase() : event.code

  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', ' '].includes(key)) {
    event.preventDefault()
  }

  keys[key] = true
}

function handleKeyUp(event) {
  const key = event.code.startsWith('Key') ? event.code.slice(3).toLowerCase() : event.code

  keys[key] = false
}

async function save() {
  if (!props.signed) return
  try {
    await api('/api/progress', 'PUT', {
      level: level.value + 1, health: health.value,
      seconds: Math.round((Date.now() - startedAt) / 1000)
    })
    emit('saved', level.value + 1)
  } catch (e) { saveError.value = e.message }
}

function nextLevel() {
  level.value++
  restartGame()
}

onMounted(() => {
  restartGame()
  window.addEventListener('keydown', handleKeyDown)
  window.addEventListener('keyup', handleKeyUp)
  gameLoop()
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
  window.removeEventListener('keyup', handleKeyUp)
  cancelAnimationFrame(animationId)
})

function restartGame() {
  map = LEVELS[level.value].map
  pages = loadPages()
  enemy.speed = LEVELS[level.value].speed
  startedAt = Date.now()
  player.x = 64
  player.y = 64

  enemy.x = 550
  enemy.y = 180
  enemy.direction = 1
  enemy.chasing = false

  health.value = maxHealth
  collected.value = 0
  won.value = false
  lost.value = false

  invulnerableUntil = 0

}

function triggerScare() {
  if (scareVisible.value) return

  scareVisible.value = true

  setTimeout(() => {
    scareVisible.value = false
  }, 1800)
}
</script>

<template>
  <main class="game">
    <header class="game-header">
      <div>
        <span class="eyebrow">KAFKA: BETWEEN TWO WORLDS</span>
        <h1>{{ LEVELS[level].name }}</h1>
      </div>

     <div class="stats">
  <div class="progress">
    <span>MEMORY FRAGMENTS</span>
    <strong>{{ collected }} / 3</strong>
  </div>

  <div class="progress">
    <span>HEALTH</span>
    <strong class="health">
      {{ '♥ '.repeat(health) }}{{ '♡ '.repeat(maxHealth - health) }}
    </strong>
  </div>
</div>
    </header>

    <section class="game-area">
      <canvas
        ref="canvas"
        width="800"
        height="512"
        aria-label="Игровая карта библиотеки"
      ></canvas>

<div v-if="scareVisible" class="jumpscare">
  <img
    :src="scareImage"
    alt="Terrifying creature"
    class="jumpscare-image"
  />
</div>

      <div v-if="won" class="win-overlay">
        <span class="eyebrow">CHAPTER COMPLETE</span>
        <h2>{{ level === 3 ? "You crossed to the other shore." : "The door is open." }}</h2>
        <p v-if="saveError">{{ saveError }}</p>
        <button v-if="level < 3" @click="nextLevel">NEXT LEVEL</button>
        <p>You found all three memory fragments.</p>
        <button @click="$emit('exit')">RETURN TO MENU</button>
      </div>

     <div v-else-if="lost" class="win-overlay">
  <span class="eyebrow">END OF THE JOURNEY</span>
  <h2>The shadows found you.</h2>
  <p>Your memories remain somewhere in the library.</p>

  <button @click="restartGame">
    TRY AGAIN
  </button>

  <button @click="$emit('exit')">
    RETURN TO MENU
  </button>
</div>
    </section>

    <footer class="game-footer">
      <p>WASD / ARROWS — MOVE</p>
      <p>COLLECT THE THREE FRAGMENTS</p>
      <button @click="$emit('exit')">← EXIT GAME</button>
    </footer>
  </main>
</template>

<style scoped>
.game {
  min-height: 100vh;
  padding: 45px 5%;
  box-sizing: border-box;
  background: #101523;
  color: #e5e0e9;
  font-family: Georgia, serif;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.game-header,
.game-footer {
  width: min(100%, 900px);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
}

.eyebrow,
.progress span,
.game-footer p {
  font: 10px Arial, sans-serif;
  letter-spacing: 2px;
  color: #9695ae;
}

.game-header h1 {
  font-size: 30px;
  font-weight: 400;
  margin: 12px 0 25px;
}

.progress {
  text-align: right;
}

.progress strong {
  display: block;
  margin-top: 8px;
  color: #d7bfdc;
  font-size: 22px;
  font-weight: 400;
}

.game-area {
  position: relative;
  width: min(100%, 800px);
  border: 1px solid #57536d;
  box-shadow: 0 20px 70px #0008;
  line-height: 0;
}

canvas {
  display: block;
  width: 100%;
  height: auto;
  image-rendering: pixelated;
}

.game-footer {
  margin-top: 22px;
  flex-wrap: wrap;
}

.game-footer button,
.win-overlay button {
  padding: 12px 18px;
  background: transparent;
  border: 1px solid #77718d;
  color: #ded8e7;
  letter-spacing: 2px;
  font-size: 10px;
  cursor: pointer;
}

.win-overlay {
  position: absolute;
  inset: 0;
  background: rgba(10, 14, 29, 0.92);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  line-height: 1.5;
}

.win-overlay h2 {
  font-size: 32px;
  font-weight: 400;
}

.win-overlay p {
  color: #aaa7bb;
  margin-bottom: 25px;
}

@media (max-width: 600px) {
  .game {
    padding: 25px 4%;
  }

  .game-header h1 {
    font-size: 22px;
  }

  .game-footer {
    justify-content: center;
  }
}
.jumpscare {
  position: absolute;
  inset: 0;
  z-index: 100;
  background: rgba(0, 0, 0, 0.96);

  display: flex;
  justify-content: center;
  align-items: center;

  animation: jumpscareFade 1.8s ease-out forwards;
}

.jumpscare-image {
  width: 100%;
  height: 100%;
  object-fit: contain;

  animation: monsterAppear 0.2s ease-out;
}

@keyframes monsterAppear {
  0% {
    transform: scale(1.25);
  }
  100% {
    transform: scale(1);
  }
}

@keyframes jumpscareFade {
  0%, 12% {
    opacity: 1;
  }
  100% {
    opacity: 0;
  }
}
</style>
