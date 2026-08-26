import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// 仅用于本地开发（npm run dev）的接口代理，默认走 localhost:8000；
// Docker 部署时前端由 Nginx 托管并反代 /api，不经过此配置。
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
