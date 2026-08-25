<template>
  <div class="card">
    <h1 class="page-title">我的档案</h1>
    <div v-if="auth.user">
      <div class="form-group">
        <label>用户名</label>
        <input :value="auth.user.username" disabled />
      </div>
      <div class="form-group">
        <label>邮箱</label>
        <input :value="auth.user.email" disabled />
      </div>
      <div class="form-group">
        <label>昵称</label>
        <input v-model="form.display_name" />
      </div>
      <div class="form-group">
        <label>简介</label>
        <textarea v-model="form.bio" />
      </div>
      <button @click="save">保存</button>
      <hr style="border:none;border-top:1px solid #D7CCC8;margin:20px 0" />
      <button class="btn btn-outline" @click="auth.logout()">退出登录</button>
    </div>
  </div>
</template>

<script setup>
import { reactive, watch } from 'vue'
import { useAuthStore } from '../stores/auth'
import { authApi } from '../api'

const auth = useAuthStore()
const form = reactive({
  display_name: auth.user?.display_name || '',
  bio: auth.user?.bio || '',
})

// 用户信息是异步加载的，刷新页面时 setup 阶段 auth.user 可能仍为 null，
// 加载完成后同步填充表单
watch(
  () => auth.user,
  (user) => {
    if (user) {
      form.display_name = user.display_name || ''
      form.bio = user.bio || ''
    }
  },
  { immediate: true }
)

async function save() {
  await authApi.updateMe(form)
  await auth.loadUser()
  alert('已保存')
}
</script>
