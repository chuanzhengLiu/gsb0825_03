<template>
  <div>
    <div class="card" style="display:flex;justify-content:space-between;align-items:center">
      <h1 class="page-title" style="margin:0">冲煮记录</h1>
      <router-link to="/brews/new" class="btn">+ 记录</router-link>
    </div>

    <div v-if="loading" class="empty">加载中...</div>
    <div v-else-if="brewStore.brews.length === 0" class="empty">暂无记录，快去冲煮一杯吧！</div>

    <div v-for="b in brewStore.brews" :key="b.id" class="card">
      <div style="display:flex;justify-content:space-between;align-items:flex-start">
        <div>
          <strong style="font-size:18px">{{ b.bean_name || '未命名' }}</strong>
          <div style="font-size:13px;color:var(--muted);margin-top:2px">{{ formatDate(b.created_at) }}</div>
        </div>
        <div style="text-align:right;font-size:14px">
          <div>{{ b.overall_score }} 分</div>
          <div v-if="b.extraction_yield" style="color:var(--muted);font-size:13px">萃取率 {{ b.extraction_yield }}%</div>
        </div>
      </div>
      <div style="margin-top:10px;font-size:14px;color:var(--muted)">
        {{ b.coffee_weight_g }}g 粉 / {{ b.water_weight_g }}g 水 · {{ b.water_temp_c }}°C · {{ b.grind_size }} · {{ formatTime(b.total_time_seconds) }}
      </div>
      <div style="margin-top:10px;display:flex;gap:8px">
        <router-link :to="`/brews/${b.id}/edit`" class="btn btn-outline" style="padding:6px 12px;font-size:13px">编辑</router-link>
        <button class="btn btn-danger" style="padding:6px 12px;font-size:13px" @click="remove(b.id)">删除</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useBrewStore } from '../stores/brew'
import { brewApi } from '../api'

const brewStore = useBrewStore()
const loading = ref(false)

function formatDate(iso) {
  return new Date(iso).toLocaleString('zh-CN')
}

function formatTime(sec) {
  if (!sec) return '0:00'
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m}:${s.toString().padStart(2, '0')}`
}

async function remove(id) {
  if (!confirm('确定删除这条记录吗？')) return
  await brewApi.delete(id)
  await brewStore.fetchBrews()
}

onMounted(async () => {
  loading.value = true
  await brewStore.fetchBrews()
  loading.value = false
})
</script>
