import { fileURLToPath } from 'node:url'
import react from '@vitejs/plugin-react'
import { defineConfig, searchForWorkspaceRoot } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],

  server: {
    fs: {
      allow: [
        searchForWorkspaceRoot(fileURLToPath(new URL('.', import.meta.url))),
        fileURLToPath(new URL('../backend/bakery_demo_sales.json', import.meta.url)),
        fileURLToPath(new URL('../backend/bakery_seed.json', import.meta.url))
      ]
    },
    proxy: {
      '/api': 'http://127.0.0.1:8000'
    }
  }
})
