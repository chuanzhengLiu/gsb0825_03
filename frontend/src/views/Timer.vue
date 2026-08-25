<template>
  <div>
    <div class="card" style="text-align:center">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <select v-model="selectedRecipeId" @change="loadRecipe" style="width:auto;min-width:160px">
          <option :value="null">选择方案...</option>
          <optgroup label="官方预设">
            <option v-for="r in presetRecipes" :key="r.id" :value="r.id">{{ r.name }}</option>
          </optgroup>
          <optgroup label="我的/公开">
            <option v-for="r in userRecipes" :key="r.id" :value="r.id">{{ r.name }}</option>
          </optgroup>
        </select>
        <button type="button" class="btn btn-outline" @click="toggleNotifications">{{ notificationsEnabled ? '通知已开启' : '开启通知' }}</button>
      </div>

      <div class="timer-display">{{ displayTime }}</div>

      <div v-if="currentStep" style="margin-bottom:16px">
        <div style="font-size:20px;font-weight:600;color:var(--coffee)">{{ currentStep.name }}</div>
        <div style="color:var(--muted)">{{ currentStep.note }}</div>
      </div>

      <div style="display:flex;gap:10px;justify-content:center">
        <button v-if="!running" class="btn btn-accent" style="flex:1;max-width:160px" @click="start">开始</button>
        <button v-else class="btn btn-outline" style="flex:1;max-width:160px" @click="pause">暂停</button>
        <button class="btn" @click="reset">重置</button>
      </div>
    </div>

    <div class="card">
      <h2>冲煮步骤</h2>
      <div class="step-list">
        <div
          v-for="(step, idx) in steps"
          :key="idx"
          class="step-item"
          :class="{ active: idx === currentIndex, done: idx < currentIndex }"
        >
          <div>
            <strong>{{ idx + 1 }}. {{ step.name }}</strong>
            <div style="font-size:13px;color:var(--muted);margin-top:2px">{{ step.note }}</div>
          </div>
          <div style="text-align:right">
            <div>{{ formatTime(step.duration_seconds) }}</div>
            <div v-if="step.target_water_g" style="font-size:13px;color:var(--muted)">目标 {{ step.target_water_g }}g</div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="finished" class="card" style="text-align:center">
      <h2>🎉 冲煮完成！</h2>
      <p>总用时 {{ displayTime }}</p>
      <router-link v-if="auth.isLoggedIn" to="/brews/new" class="btn">记录这次冲煮</router-link>
      <router-link v-else to="/login" class="btn">登录后记录</router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { recipeApi } from '../api'
import { useBrewStore } from '../stores/brew'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const brewStore = useBrewStore()
const auth = useAuthStore()

const selectedRecipeId = ref(null)
const steps = ref([{ name: '自由计时', duration_seconds: 180, note: '无方案，自由掌控时间', target_water_g: null }])
const currentIndex = ref(0)
const elapsed = ref(0)
const running = ref(false)
const finished = ref(false)
const notificationsEnabled = ref(false)
let timer = null

const recipes = computed(() => brewStore.recipes)
const presetRecipes = computed(() => recipes.value.filter(r => r.is_preset))
const userRecipes = computed(() => recipes.value.filter(r => !r.is_preset))

const totalDuration = computed(() => steps.value.reduce((sum, s) => sum + (s.duration_seconds || 0), 0))
const displayTime = computed(() => {
  const sec = Math.min(elapsed.value, totalDuration.value)
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m}:${s.toString().padStart(2, '0')}`
})

const currentStep = computed(() => steps.value[currentIndex.value] || null)

function formatTime(sec) {
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m}:${s.toString().padStart(2, '0')}`
}

function stepEndTimes() {
  let acc = 0
  return steps.value.map(s => {
    acc += s.duration_seconds || 0
    return acc
  })
}

function updateCurrentIndex() {
  const ends = stepEndTimes()
  for (let i = 0; i < ends.length; i++) {
    if (elapsed.value < ends[i]) {
      if (currentIndex.value !== i) {
        currentIndex.value = i
        notifyStep(steps.value[i])
        playBeep()
      }
      return
    }
  }
  currentIndex.value = steps.value.length
}

function start() {
  if (finished.value) reset()
  running.value = true
  ensureAudioContext()
  timer = setInterval(() => {
    elapsed.value++
    updateCurrentIndex()
    if (elapsed.value >= totalDuration.value) {
      finish()
    }
  }, 1000)
}

function pause() {
  running.value = false
  clearInterval(timer)
}

function reset() {
  pause()
  elapsed.value = 0
  currentIndex.value = 0
  finished.value = false
}

function finish() {
  pause()
  elapsed.value = totalDuration.value
  finished.value = true
  playBeep(880, 0.3)
  setTimeout(() => playBeep(880, 0.3), 400)
  if (notificationsEnabled.value) {
    new Notification('BrewTimer', { body: '冲煮完成！ enjoy your coffee ☕' })
  }
}

function loadRecipe() {
  const r = recipes.value.find(x => x.id === Number(selectedRecipeId.value))
  if (r) {
    steps.value = r.steps.length ? r.steps : [{ name: '冲煮', duration_seconds: r.total_time_seconds, note: '', target_water_g: r.water_weight_g }]
    reset()
  }
}

// Web Audio API 提示音
let audioCtx = null
function ensureAudioContext() {
  if (!audioCtx) {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)()
  }
  if (audioCtx.state === 'suspended') {
    audioCtx.resume()
  }
}

function playBeep(freq = 660, duration = 0.15) {
  ensureAudioContext()
  const osc = audioCtx.createOscillator()
  const gain = audioCtx.createGain()
  osc.type = 'sine'
  osc.frequency.value = freq
  osc.connect(gain)
  gain.connect(audioCtx.destination)
  const now = audioCtx.currentTime
  osc.start(now)
  gain.gain.setValueAtTime(0.3, now)
  gain.gain.exponentialRampToValueAtTime(0.001, now + duration)
  osc.stop(now + duration)
}

function notifyStep(step) {
  if (notificationsEnabled.value) {
    new Notification('BrewTimer', { body: `进入：${step.name}` })
  }
}

function toggleNotifications() {
  if (!('Notification' in window)) {
    alert('浏览器不支持桌面通知')
    return
  }
  Notification.requestPermission().then(permission => {
    notificationsEnabled.value = permission === 'granted'
  })
}

onMounted(async () => {
  await brewStore.fetchRecipes()
  if (route.query.recipe) {
    selectedRecipeId.value = Number(route.query.recipe)
    loadRecipe()
  }
  if ('Notification' in window && Notification.permission === 'granted') {
    notificationsEnabled.value = true
  }
})

onUnmounted(() => {
  clearInterval(timer)
})
</script>
