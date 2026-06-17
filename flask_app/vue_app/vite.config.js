import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    https: false,
    host: '0.0.0.0',
    port: 5174,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true,
        secure: false
      }
    }
  },
  resolve: {
    alias: {
      '@': '/src'
    }
  },
  build: {
    // 生产环境优化
    target: 'es2015',
    outDir: '../static/dist',  // 输出到 Flask static 目录
    assetsDir: 'assets',
    sourcemap: false,  // 关闭 sourcemap 减少体积
    minify: 'terser',  // 使用 terser 压缩
    terserOptions: {
      compress: {
        drop_console: true,  // 移除 console.log
        drop_debugger: true
      }
    },
    rollupOptions: {
      output: {
        // 代码分割
        manualChunks: {
          vendor: ['vue', 'vue-router', 'pinia', 'axios', 'chart.js'],
          health: ['./src/views/HealthView.vue'],
          mental: ['./src/views/MentalView.vue']
        },
        chunkFileNames: 'js/[name]-[hash].js',
        entryFileNames: 'js/[name]-[hash].js',
        assetFileNames: '[ext]/[name]-[hash].[ext]'
      }
    },
    chunkSizeWarningLimit: 500,
    cssCodeSplit: true
  },
  performance: {
    maxAssetSize: 300000,  // 300kb
    maxEntrypointSize: 500000  // 500kb
  }
})
