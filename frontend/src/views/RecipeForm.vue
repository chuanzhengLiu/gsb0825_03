<template>
  <div class="card">
    <h1 class="page-title">{{ isEdit ? '编辑方案' : '新建方案' }}</h1>
    <form @submit.prevent="submit">
      <div class="form-group">
        <label>方案名称</label>
        <input v-model="form.name" required />
      </div>

      <div class="grid-2">
        <div class="form-group">
          <label>器具</label>
          <select v-model="form.method" required>
            <option value="v60">V60</option>
            <option value="french_press">法压壶</option>
            <option value="aeropress">爱乐压</option>
            <option value="siphon">虹吸壶</option>
            <option value="chemex">Chemex</option>
            <option value="kalita">Kalita</option>
            <option value="other">其他</option>
          </select>
        </div>
        <div class="form-group">
          <label>公开方案</label>
          <select v-model="form.is_public">
            <option :value="false">仅自己可见</option>
            <option :value="true">公开</option>
          </select>
        </div>
      </div>

      <div class="grid-2">
        <div class="form-group">
          <label>水温 (°C)</label>
          <input v-model.number="form.water_temp_c" type="number" step="0.5" required />
        </div>
        <div class="form-group">
          <label>研磨度</label>
          <input v-model="form.grind_size" required />
        </div>
      </div>

      <div class="grid-2">
        <div class="form-group">
          <label>咖啡粉重 (g)</label>
          <input v-model.number="form.coffee_weight_g" type="number" step="0.1" required />
        </div>
        <div class="form-group">
          <label>注水量 (g)</label>
          <input v-model.number="form.water_weight_g" type="number" step="1" required />
        </div>
      </div>

      <div class="form-group">
        <label>总时长 (秒)</label>
        <input v-model.number="form.total_time_seconds" type="number" required />
      </div>

      <div class="form-group">
        <label>描述</label>
        <textarea v-model="form.description" />
      </div>

      <div class="card" style="background:var(--bg)">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <h3 style="margin:0">冲煮步骤</h3>
          <button type="button" class="btn" @click="addStep">+ 添加步骤</button>
        </div>
        <div v-for="(step, idx) in form.steps" :key="idx" style="margin-top:12px">
          <div class="grid-2">
            <div class="form-group" style="margin:0">
              <input v-model="step.name" placeholder="步骤名称" required />
            </div>
            <div class="form-group" style="margin:0;display:flex;gap:8px">
              <input v-model.number="step.duration_seconds" type="number" placeholder="秒数" required />
              <input v-model.number="step.target_water_g" type="number" placeholder="目标水量(g)" />
              <button type="button" class="btn btn-danger" @click="removeStep(idx)">×</button>
            </div>
          </div>
          <input v-model="step.note" placeholder="备注" style="margin-top:8px" />
        </div>
      </div>

      <p v-if="error" style="color:var(--danger)">{{ error }}</p>
      <button type="submit" :disabled="saving">{{ saving ? '保存中...' : '保存' }}</button>
    </form>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { recipeApi } from '../api'

const route = useRoute()
const router = useRouter()
const isEdit = ref(false)
const saving = ref(false)
const error = ref('')

const form = reactive({
  name: '',
  method: 'v60',
  is_public: false,
  water_temp_c: 92,
  coffee_weight_g: 15,
  water_weight_g: 240,
  grind_size: '中细研磨',
  total_time_seconds: 150,
  description: '',
  steps: [
    { name: '闷蒸', duration_seconds: 30, target_water_g: 30, note: '绕圈注水 30g' },
    { name: '第一段注水', duration_seconds: 40, target_water_g: 120, note: '小水流绕圈注水' },
    { name: '第二段注水', duration_seconds: 40, target_water_g: 200, note: '中水流绕圈注水' },
    { name: '收尾', duration_seconds: 40, target_water_g: 240, note: '中心注水等待流尽' },
  ],
})

function addStep() {
  form.steps.push({ name: '', duration_seconds: 30, target_water_g: null, note: '' })
}

function removeStep(idx) {
  form.steps.splice(idx, 1)
}

async function submit() {
  saving.value = true
  error.value = ''
  try {
    if (isEdit.value) {
      await recipeApi.update(route.params.id, form)
    } else {
      await recipeApi.create(form)
    }
    router.push('/recipes')
  } catch (e) {
    error.value = e.response?.data?.detail || '保存失败'
  } finally {
    saving.value = false
  }
}

async function load() {
  if (route.params.id) {
    isEdit.value = true
    const { data } = await recipeApi.get(route.params.id)
    Object.assign(form, data)
  }
}

onMounted(load)
</script>
