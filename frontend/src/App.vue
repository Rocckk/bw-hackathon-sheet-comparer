<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
    <!-- Header -->
    <header class="bg-white shadow sticky top-0 z-10">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div class="flex items-center justify-between">
          <div>
            <h1 class="text-3xl font-bold text-gray-900">Spreadsheet Comparer</h1>
            <p class="text-gray-600 text-sm mt-1">AI-Powered Sheet Analysis & Diff</p>
          </div>
          <div class="text-right">
            <p class="text-sm text-gray-500">v0.1.0</p>
            <p v-if="apiStatus" class="text-xs text-green-600 mt-1">✓ Backend connected</p>
            <p v-else class="text-xs text-red-600 mt-1">✗ Backend unavailable</p>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Error Alert -->
      <div
        v-if="diffStore.error"
        class="mb-6 p-4 bg-red-50 border border-red-300 rounded-lg"
      >
        <p class="text-red-800 font-medium">Error</p>
        <p class="text-red-700 text-sm mt-1">{{ diffStore.error }}</p>
        <button
          @click="diffStore.clearError()"
          class="mt-2 text-sm text-red-600 hover:text-red-800 underline"
        >
          Dismiss
        </button>
      </div>

      <!-- File Uploader -->
      <FileUploader />

      <!-- Diff Viewer -->
      <div v-if="diffStore.hasResult" class="mt-8">
        <DiffViewer />

        <!-- AI Analysis Panel -->
        <AIAnalysisPanel />

        <!-- New Comparison Button -->
        <div class="mt-6 flex justify-center">
          <button
            @click="startNewComparison"
            class="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition font-medium"
          >
            Compare Another Pair
          </button>
        </div>
      </div>
    </main>

    <!-- Footer -->
    <footer class="bg-white border-t border-gray-200 mt-12">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <p class="text-center text-gray-600 text-sm">
          Spreadsheet Comparer &copy; 2026 - Built with Vue 3 + FastAPI + Gemini AI
        </p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useDiffStore } from './stores/diffStore'
import FileUploader from './components/FileUploader.vue'
import DiffViewer from './components/DiffViewer.vue'
import AIAnalysisPanel from './components/AIAnalysisPanel.vue'
import { api } from './services/api'

const diffStore = useDiffStore()
const apiStatus = ref(false)

onMounted(async () => {
  try {
    await api.health()
    apiStatus.value = true
  } catch (error) {
    apiStatus.value = false
    console.warn('Backend health check failed:', error)
  }
})

const startNewComparison = () => {
  diffStore.clearResult()
}
</script>

<style scoped>
</style>
