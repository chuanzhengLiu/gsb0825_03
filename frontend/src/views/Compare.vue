<template>
  <div>
    <div class="card">
      <h1 class="page-title" style="margin:0">历史对比分析</h1>
    </div>

    <div v-if="loading" class="empty">加载中...</div>
    <div v-else-if="brewStore.insights.length === 0" class="empty">记录还不够多，多喝几杯再来对比吧～</div>

    <div v-for="insight in brewStore.insights" :key="insight.bean_name" class="card">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <strong style="font-size:18px">{{ insight.bean_name }}</strong>
        <span class="badge">均分 {{ insight.avg_score }}</span>
      </div>

      <div class="card" style="background:var(--bg);margin:12px 0 0">
        <strong>🏆 最佳参数（{{ insight.best_score }} 分）</strong>
        <div style="margin-top:6px;font-size:14px;color:var(--muted)">
          研磨: {{ insight.best_params.grind_size || '-' }} ·
          水温: {{ insight.best_params.water_temp_c || '-' }}°C ·
          时间: {{ formatTime(insight.best_params.total_time_seconds) }} ·
          粉水: {{ insight.best_params.coffee_weight_g }}g / {{ insight.best_params.water_weight_g }}g
        </div>
      </div>

      <div style="margin-top:12px">
        <strong>历次记录</strong>
        <div class="step-list" style="margin-top:8px">
          <div v-for="s in insight.sessions" :key="s.id" class="step-item">
            <div>
              <div>{{ s.grind_size }} · {{ s.water_temp_c }}°C · {{ formatTime(s.total_time_seconds) }}</div>
              <div v-if="s.extraction_yield" style="font-size:13px;color:var(--muted)">萃取率 {{ s.extraction_yield }}%</div>
            </div>
            <div>{{ s.overall_score }} 分</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useBrewStore } from '../stores/brew'

const brewStore = useBrewStore()
const loading = ref(false)

function formatTime(sec) {
  if (!sec) return '0:00'
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m}:${s.toString().padStart(2, '0')}`
}

onMounted(async () => {
  loading.value = true
  await brewStore.fetchInsights()
  loading.value = false
})
</script>
