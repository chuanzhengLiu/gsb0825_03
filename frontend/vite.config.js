import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// 本地开发默认走 localhost；Docker 中通过 VITE_PROXY_TARGET 指向 backend 服务
const proxyTarget = process.env.VITE_PROXY_TARGET || 'http://localhost:8000'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: proxyTarget,
        changeOrigin: true,
      },
    },
  },
})
