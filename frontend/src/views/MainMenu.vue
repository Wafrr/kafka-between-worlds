
<script setup>
import { ref } from 'vue'

const emit = defineEmits(['start-game'])
const showIntro = ref(false)
const showSettings = ref(false)

function startGame() {
  emit('start-game')
}</script>

<template>
  <main class="game-screen">
    <div class="moon"></div>
    <div class="stars"></div>

    <div class="atmosphere">
      <span class="subtitle">A JOURNEY BETWEEN DREAMS AND REALITY</span>

      <template v-if="!showIntro && !showSettings">
        <section class="main-menu">
          <div class="japanese-title">世界のあいだ</div>

          <h1>KAFKA</h1>
          <div class="title-line"></div>
          <h2>BETWEEN TWO WORLDS</h2>

          <p class="description">
            Some doors should never be opened.
          </p>

          <nav class="menu-buttons">
            <button class="menu-button primary" @click="startGame">
              NEW JOURNEY <span>→</span>
            </button>

            <button class="menu-button" disabled>
              CONTINUE
            </button>

            <button
              class="menu-button"
              @click="showSettings = true"
            >
              SETTINGS
            </button>
          </nav>

          <div class="version">AN ORIGINAL ADVENTURE · 2026</div>
        </section>
      </template>

      <section v-else-if="showIntro" class="story-panel">
        <div class="chapter">PROLOGUE · 01</div>
        <h2>The beginning of the journey</h2>

        <p>
          The night was unusually quiet.
          Somewhere beyond the familiar streets,
          the ocean was calling.
        </p>

        <p>
          Kafka didn't know where the road would lead.
          He only knew that he had to keep moving.
        </p>

        <button class="menu-button primary" @click="showIntro = false">
          BACK TO MENU <span>←</span>
        </button>
      </section>

      <section v-else class="story-panel">
        <div class="chapter">SETTINGS</div>
        <h2>Game settings</h2>
        <p>Settings will be available here.</p>

        <button class="menu-button primary" @click="showSettings = false">
          BACK <span>←</span>
        </button>
      </section>
    </div>

    <footer class="footer">
      <span>© KAFKA: BETWEEN TWO WORLDS</span>
      <span>SP / JP · 35°N 134°E</span>
    </footer>
  </main>
</template>

<style scoped>
.game-screen {
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background:
    linear-gradient(180deg, rgba(7, 12, 27, 0.3), rgba(7, 12, 27, 0.85)),
    radial-gradient(ellipse at 70% 35%, #34445f 0%, transparent 35%),
    linear-gradient(145deg, #18243a, #080d1b 75%);
  color: #e7e5ed;
  font-family: Georgia, serif;
}

.moon {
  position: absolute;
  width: 115px;
  height: 115px;
  top: 13%;
  right: 17%;
  border-radius: 50%;
  background: #e1dce0;
  box-shadow: 0 0 55px rgba(205, 206, 226, 0.2);
  opacity: 0.8;
}

.stars {
  position: absolute;
  inset: 0;
  opacity: 0.55;
  background-image:
    radial-gradient(1px 1px at 12% 20%, white 99%, transparent),
    radial-gradient(1px 1px at 35% 15%, white 99%, transparent),
    radial-gradient(2px 2px at 60% 28%, white 99%, transparent),
    radial-gradient(1px 1px at 82% 55%, white 99%, transparent),
    radial-gradient(1px 1px at 25% 72%, white 99%, transparent),
    radial-gradient(1px 1px at 75% 82%, white 99%, transparent);
}

.atmosphere {
  z-index: 1;
  width: min(90%, 560px);
  text-align: center;
}

.subtitle {
  font-family: Arial, sans-serif;
  font-size: 10px;
  letter-spacing: 4px;
  color: #a4a9bd;
}

.main-menu {
  margin-top: 65px;
}

.japanese-title {
  color: #b6a9c5;
  font-size: 17px;
  letter-spacing: 9px;
  margin-bottom: 12px;
}

h1 {
  font-family: Georgia, serif;
  font-size: clamp(68px, 12vw, 110px);
  font-weight: 400;
  letter-spacing: 12px;
  line-height: 1;
  margin: 0;
}

.title-line {
  height: 1px;
  width: 190px;
  margin: 20px auto;
  background: linear-gradient(90deg, transparent, #b9a9c8, transparent);
}

h2 {
  font-size: 16px;
  font-family: Arial, sans-serif;
  font-weight: 400;
  letter-spacing: 5px;
  color: #c1bdce;
}

.description {
  color: #969caf;
  font-style: italic;
  margin: 35px 0;
  font-size: 15px;
}

.menu-buttons {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.menu-button {
  width: 230px;
  padding: 14px 18px;
  border: 1px solid rgba(190, 185, 210, 0.3);
  background: rgba(15, 21, 39, 0.55);
  color: #d8d5e2;
  font-family: Arial, sans-serif;
  font-size: 10px;
  letter-spacing: 3px;
  cursor: pointer;
  transition: 0.25s;
}

.menu-button:hover:not(:disabled) {
  border-color: #d3c4df;
  background: rgba(105, 99, 137, 0.25);
  transform: translateY(-2px);
}

.menu-button.primary {
  border-color: #b6a6c8;
  background: rgba(116, 102, 143, 0.2);
}

.menu-button span {
  margin-left: 12px;
}

.menu-button:disabled {
  opacity: 0.35;
  cursor: not-allowed;
}

.version {
  margin-top: 45px;
  color: #707990;
  font: 9px Arial, sans-serif;
  letter-spacing: 2px;
}

.story-panel {
  margin: 55px auto 0;
  max-width: 470px;
  padding: 35px;
  background: rgba(8, 13, 27, 0.7);
  border: 1px solid rgba(190, 185, 210, 0.25);
  text-align: left;
}

.story-panel .chapter {
  color: #b7a8c8;
  font: 10px Arial, sans-serif;
  letter-spacing: 3px;
}

.story-panel h2 {
  margin: 25px 0;
  letter-spacing: 1px;
  font-family: Georgia, serif;
  font-size: 25px;
}

.story-panel p {
  color: #b3b4c3;
  font-size: 15px;
  line-height: 1.9;
}

.story-panel .menu-button {
  margin-top: 25px;
}

.footer {
  position: absolute;
  bottom: 22px;
  left: 30px;
  right: 30px;
  display: flex;
  justify-content: space-between;
  color: #788096;
  font: 9px Arial, sans-serif;
  letter-spacing: 1px;
}

@media (max-width: 600px) {
  .moon {
    width: 75px;
    height: 75px;
    right: 10%;
  }

  .footer {
    left: 15px;
    right: 15px;
    font-size: 7px;
  }
}
</style>
