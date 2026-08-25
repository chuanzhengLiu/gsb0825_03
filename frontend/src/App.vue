<template>
  <div>
    <nav class="navbar">
      <div class="container">
        <router-link to="/" class="logo">☕ BrewTimer</router-link>
        <div>
          <router-link to="/">首页</router-link>
          <router-link to="/recipes">方案</router-link>
          <router-link to="/timer">计时</router-link>
          <router-link to="/compare">对比</router-link>
          <router-link to="/community">社区</router-link>
          <template v-if="auth.isLoggedIn">
            <router-link to="/brews">记录</router-link>
            <router-link to="/profile">我的</router-link>
            <a href="#" @click.prevent="auth.logout()">退出</a>
          </template>
          <template v-else>
            <router-link to="/login">登录</router-link>
            <router-link to="/register">注册</router-link>
          </template>
        </div>
      </div>
    </nav>
    <main class="container">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useAuthStore } from './stores/auth'

const auth = useAuthStore()
onMounted(() => {
  auth.loadUser()
})
</script>
