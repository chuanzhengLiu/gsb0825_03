import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '../api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')
  const isLoggedIn = computed(() => !!token.value)

  async function loadUser() {
    if (!token.value) return
    try {
      const { data } = await authApi.me()
      user.value = data
    } catch (e) {
      logout()
    }
  }

  async function login(credentials) {
    const { data } = await authApi.login(credentials)
    token.value = data.access_token
    localStorage.setItem('token', data.access_token)
    await loadUser()
  }

  async function register(info) {
    await authApi.register(info)
    await login({ username: info.username, password: info.password })
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
  }

  return { user, token, isLoggedIn, loadUser, login, register, logout }
})
