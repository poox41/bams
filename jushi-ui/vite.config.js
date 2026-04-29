import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: {
      '/api/port-list': {
        target: process.env.VITE_PORT_API_BASE || 'http://192.168.10.227:8091',
        changeOrigin: true
      },
      '/api': {
        target: process.env.VITE_DEPLOY_API_BASE || 'http://192.168.10.227:8080',
        changeOrigin: true
      }
    }
  }
})