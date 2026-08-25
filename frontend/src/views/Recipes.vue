<template>
  <div>
    <div class="card" style="display:flex;justify-content:space-between;align-items:center">
      <h1 class="page-title" style="margin:0">冲煮方案</h1>
      <router-link v-if="auth.isLoggedIn" to="/recipes/new" class="btn">+ 新建</router-link>
    </div>

    <div class="card">
      <div class="form-group" style="margin:0">
        <label>过滤器具</label>
        <select v-model="filterMethod" @change="load">
          <option value="">全部</option>
          <option value="v60">V60</option>
          <option value="french_press">法压壶</option>
          <option value="aeropress">爱乐压</option>
          <option value="siphon">虹吸壶</option>
          <option value="chemex">Chemex</option>
          <option value="kalita">Kalita</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="empty">加载中...</div>
    <div v-else-if="brewStore.recipes.length === 0" class="empty">暂无方案</div>

    <div v-for="r in brewStore.recipes" :key="r.id" class="card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start">
        <div>
          <router-link :to="`/recipes/${r.id}`">
            <strong style="font-size:18px">{{ r.name }}</strong>
          </router-link>
          <div style="margin-top:4px">
            <span class="badge">{{ methodLabel(r.method) }}</span>
            <span v-if="r.is_preset" class="badge" style="margin-left:6px">官方预设</span>
          </div>
        </div>
        <div style="text-align:right;font-size:14px;color:var(--muted)">
          {{ r.coffee_weight_g }}g 粉 / {{ r.water_weight_g }}g 水
          <br />
          {{ r.water_temp_c }}°C · {{ formatTime(r.total_time_seconds) }}
        </div>
      </div>
      <p v-if="r.description" style="margin:10px 0 0;color:var(--muted);font-size:14px">{{ r.description }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useBrewStore } from '../stores/brew'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const brewStore = useBrewStore()
const loading = ref(false)
const filterMethod = ref('')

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
  loading.value = true
  await brewStore.fetchRecipes({ method: filterMethod.value || undefined })
  loading.value = false
}

onMounted(load)
</script>
