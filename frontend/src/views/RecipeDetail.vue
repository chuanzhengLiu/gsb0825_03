<template>
  <div v-if="recipe">
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start">
        <div>
          <h1 class="page-title" style="margin:0">{{ recipe.name }}</h1>
          <span class="badge">{{ methodLabel(recipe.method) }}</span>
          <span v-if="recipe.is_preset" class="badge" style="margin-left:6px">官方预设</span>
        </div>
        <div v-if="canEdit" style="display:flex;gap:8px">
          <router-link :to="`/recipes/${recipe.id}/edit`" class="btn btn-outline">编辑</router-link>
          <button class="btn btn-danger" @click="remove">删除</button>
        </div>
      </div>
      <p v-if="recipe.description" style="margin-top:10px">{{ recipe.description }}</p>
      <div class="grid-2" style="margin-top:14px;font-size:14px">
        <div class="card" style="background:var(--bg);margin:0">
          <strong>水温</strong>
          <div style="font-size:22px">{{ recipe.water_temp_c }}°C</div>
        </div>
        <div class="card" style="background:var(--bg);margin:0">
          <strong>粉水比</strong>
          <div style="font-size:22px">1:{{ ratio }}</div>
        </div>
        <div class="card" style="background:var(--bg);margin:0">
          <strong>研磨度</strong>
          <div style="font-size:22px">{{ recipe.grind_size }}</div>
        </div>
        <div class="card" style="background:var(--bg);margin:0">
          <strong>总时长</strong>
          <div style="font-size:22px">{{ formatTime(recipe.total_time_seconds) }}</div>
        </div>
      </div>
    </div>

    <div class="card">
      <h2>冲煮步骤</h2>
      <div class="step-list">
        <div v-for="(step, idx) in recipe.steps" :key="idx" class="step-item">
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

    <div class="card" style="text-align:center">
      <router-link :to="`/timer?recipe=${recipe.id}`" class="btn btn-accent" style="width:100%">使用此方案开始计时</router-link>
    </div>
  </div>

  <div v-else class="empty">加载中...</div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { recipeApi } from '../api'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const recipe = ref(null)

const canEdit = computed(() => {
  return auth.isLoggedIn && recipe.value && !recipe.value.is_preset && recipe.value.owner_id === auth.user?.id
})

const ratio = computed(() => {
  if (!recipe.value) return 0
  return Math.round(recipe.value.water_weight_g / recipe.value.coffee_weight_g)
})

const methodMap = {
  v60: 'V60',
  french_press: '法压壶',
  aeropress: '爱乐压',
  siphon: '虹吸壶',
  chemex: 'Chemex',
  kalita: 'Kalita',
  other: '其他',
}

function methodLabel(m) {
  return methodMap[m] || m
}

function formatTime(sec) {
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m}:${s.toString().padStart(2, '0')}`
}

async function load() {
  const { data } = await recipeApi.get(route.params.id)
  recipe.value = data
}

async function remove() {
  if (!confirm('确定删除这个方案吗？')) return
  await recipeApi.delete(route.params.id)
  router.push('/recipes')
}

onMounted(load)
</script>
