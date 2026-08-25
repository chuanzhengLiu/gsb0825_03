import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    // 仅在“已登录会话失效”时跳转登录页；登录/注册接口自身的 401（如密码错误）
    // 交给页面展示错误信息，避免强制刷新把错误提示吞掉。
    const url = error.config?.url || ''
    const isAuthEndpoint = url.includes('/auth/login') || url.includes('/auth/register')
    if (error.response?.status === 401 && !isAuthEndpoint) {
      localStorage.removeItem('token')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/users/me'),
  updateMe: (data) => api.put('/users/me', data),
}

export const recipeApi = {
  list: (params) => api.get('/recipes', { params }),
  get: (id) => api.get(`/recipes/${id}`),
  create: (data) => api.post('/recipes', data),
  update: (id, data) => api.put(`/recipes/${id}`, data),
  delete: (id) => api.delete(`/recipes/${id}`),
}

export const brewApi = {
  list: (params) => api.get('/brews', { params }),
  get: (id) => api.get(`/brews/${id}`),
  create: (data) => api.post('/brews', data),
  update: (id, data) => api.put(`/brews/${id}`, data),
  delete: (id) => api.delete(`/brews/${id}`),
  compare: () => api.get('/brews/insights/compare'),
}

export const socialApi = {
  listPosts: () => api.get('/social/posts'),
  createPost: (data) => api.post('/social/posts', data),
  deletePost: (id) => api.delete(`/social/posts/${id}`),
}
