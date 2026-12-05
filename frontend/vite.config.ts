import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [vue(), tailwindcss()],
  server: {
    port: 5173,
    // En desarrollo, /api/* se reenvía a FastAPI (evita problemas de CORS)
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        // Envía X-Forwarded-For para que la API conozca la IP de cada visitante (límites por IP)
        xfwd: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
