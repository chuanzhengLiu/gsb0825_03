<template>
  <div>
    <div class="card" style="display:flex;justify-content:space-between;align-items:center">
      <h1 class="page-title" style="margin:0">社区</h1>
      <button v-if="auth.isLoggedIn" class="btn" @click="showForm = !showForm">{{ showForm ? '取消' : '分享' }}</button>
    </div>

    <div v-if="!auth.isLoggedIn" class="card">
      <router-link to="/login">登录</router-link> 后可以分享你的冲煮卡片。
    </div>

    <div v-if="showForm" class="card">
      <form @submit.prevent="createPost">
        <div class="form-group">
          <label>标题</label>
          <input v-model="postForm.title" required />
        </div>
        <div class="form-group">
          <label>关联记录</label>
          <select v-model.number="postForm.brew_id">
            <option :value="null">不关联</option>
            <option v-for="b in brewStore.brews" :key="b.id" :value="b.id">{{ b.bean_name || '未命名' }} · {{ b.overall_score }}分</option>
          </select>
        </div>
        <div class="form-group">
          <label>内容</label>
          <textarea v-model="postForm.content" />
        </div>
        <button type="submit" :disabled="posting">{{ posting ? '发布中...' : '发布' }}</button>
      </form>
    </div>

    <div v-if="loading" class="empty">加载中...</div>
    <div v-else-if="brewStore.posts.length === 0" class="empty">社区空空如也，来做第一个分享的人吧！</div>

    <div v-for="p in brewStore.posts" :key="p.id" class="card">
      <div style="display:flex;justify-content:space-between">
        <strong>{{ p.title }}</strong>
        <span style="font-size:13px;color:var(--muted)">{{ p.username }}</span>
      </div>
      <p v-if="p.content" style="margin:8px 0 0">{{ p.content }}</p>
      <div style="font-size:13px;color:var(--muted);margin-top:8px">{{ formatDate(p.created_at) }}</div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useBrewStore } from '../stores/brew'
import { useAuthStore } from '../stores/auth'
import { socialApi, brewApi } from '../api'

const brewStore = useBrewStore()
const auth = useAuthStore()
const loading = ref(false)
const showForm = ref(false)
const posting = ref(false)
const postForm = reactive({ title: '', content: '', brew_id: null })

function formatDate(iso) {
  return new Date(iso).toLocaleString('zh-CN')
}

async function createPost() {
  posting.value = true
  try {
    await socialApi.createPost(postForm)
    showForm.value = false
    postForm.title = ''
    postForm.content = ''
    postForm.brew_id = null
    await brewStore.fetchPosts()
  } finally {
    posting.value = false
  }
}

onMounted(async () => {
  loading.value = true
  await brewStore.fetchPosts()
  if (auth.isLoggedIn) {
    const { data } = await brewApi.list()
    brewStore.brews = data
  }
  loading.value = false
})
</script>
