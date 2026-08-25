<template>
  <div class="card">
    <h1 class="page-title">{{ isEdit ? '编辑记录' : '记录冲煮' }}</h1>
    <form @submit.prevent="submit">
      <div class="form-group">
        <label>方案（可选）</label>
        <select v-model.number="form.recipe_id">
          <option :value="null">无</option>
          <option v-for="r in brewStore.recipes" :key="r.id" :value="r.id">{{ r.name }}</option>
        </select>
      </div>

      <div class="grid-2">
        <div class="form-group">
          <label>豆种</label>
          <input v-model="form.bean_name" placeholder="例如：埃塞俄比亚 耶加雪菲" />
        </div>
        <div class="form-group">
          <label>产地</label>
          <input v-model="form.bean_origin" />
        </div>
      </div>

      <div class="grid-2">
        <div class="form-group">
          <label>烘焙度</label>
          <select v-model="form.roast_level">
            <option value="浅烘">浅烘</option>
            <option value="中浅烘">中浅烘</option>
            <option value="中烘">中烘</option>
            <option value="中深烘">中深烘</option>
            <option value="深烘">深烘</option>
          </select>
        </div>
        <div class="form-group">
          <label>研磨度</label>
          <input v-model="form.grind_size" placeholder="例如：中细研磨" />
        </div>
      </div>

      <div class="grid-2">
        <div class="form-group">
          <label>水温 (°C)</label>
          <input v-model.number="form.water_temp_c" type="number" step="0.5" />
        </div>
        <div class="form-group">
          <label>总时间 (秒)</label>
          <input v-model.number="form.total_time_seconds" type="number" />
        </div>
      </div>

      <div class="grid-2">
        <div class="form-group">
          <label>咖啡粉重 (g)</label>
          <input v-model.number="form.coffee_weight_g" type="number" step="0.1" />
        </div>
        <div class="form-group">
          <label>注水量 (g)</label>
          <input v-model.number="form.water_weight_g" type="number" step="1" />
        </div>
      </div>

      <div class="form-group">
        <label>咖啡液重 (g)</label>
        <input v-model.number="form.beverage_weight_g" type="number" step="1" />
      </div>

      <div class="card" style="background:var(--bg)">
        <h3 style="margin-top:0">风味自评 1-5</h3>
        <div v-for="key in scoreKeys" :key="key" class="score-row">
          <span>{{ scoreLabels[key] }}</span>
          <div class="score-dots">
            <div
              v-for="n in 5"
              :key="n"
              class="score-dot"
              :class="{ filled: n <= form[key] }"
              @click="form[key] = n"
            />
          </div>
        </div>
      </div>

      <div class="form-group">
        <label>备注</label>
        <textarea v-model="form.notes" placeholder="风味描述、改进点..." />
      </div>

      <div class="form-group">
        <label>可见性</label>
        <select v-model="form.is_public">
          <option :value="false">仅自己可见</option>
          <option :value="true">公开到社区</option>
        </select>
      </div>

      <p v-if="error" style="color:var(--danger)">{{ error }}</p>
      <button type="submit" :disabled="saving">{{ saving ? '保存中...' : '保存' }}</button>
    </form>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { brewApi, recipeApi } from '../api'
import { useBrewStore } from '../stores/brew'

const route = useRoute()
const router = useRouter()
const brewStore = useBrewStore()
const isEdit = ref(false)
const saving = ref(false)
const error = ref('')

const scoreLabels = {
  acidity_score: '酸质',
  sweetness_score: '甜感',
  bitterness_score: '苦度',
  body_score: '醇厚度',
  overall_score: '总体',
}
const scoreKeys = Object.keys(scoreLabels)

const form = reactive({
  recipe_id: null,
  bean_name: '',
  bean_origin: '',
  roast_level: '中烘',
  grind_size: '',
  water_temp_c: 92,
  coffee_weight_g: 15,
  water_weight_g: 240,
  beverage_weight_g: null,
  total_time_seconds: 150,
  acidity_score: 3,
  sweetness_score: 3,
  bitterness_score: 3,
  body_score: 3,
  overall_score: 3,
  notes: '',
  is_public: false,
})

async function submit() {
  saving.value = true
  error.value = ''
  try {
    if (isEdit.value) {
      await brewApi.update(route.params.id, form)
    } else {
      await brewApi.create(form)
    }
    router.push('/brews')
  } catch (e) {
    error.value = e.response?.data?.detail || '保存失败'
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  const { data } = await recipeApi.list()
  brewStore.recipes = data
  if (route.params.id) {
    isEdit.value = true
    const { data } = await brewApi.get(route.params.id)
    Object.assign(form, data)
  }
})
</script>
