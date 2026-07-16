<template>
  <div class="w-full mt-8">
    <!-- Analysis Section Header -->
    <div class="bg-white rounded-lg shadow-md p-6 mb-4">
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-xl font-semibold text-gray-900 flex items-center gap-2">
          <svg class="w-6 h-6 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
            <path
              d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"
            />
          </svg>
          AI-Powered Analysis
        </h3>
        <button
          v-if="!loading && analysis"
          @click="regenerateAnalysis"
          class="px-3 py-1 text-sm bg-purple-100 text-purple-800 rounded hover:bg-purple-200 transition"
        >
          🔄 Regenerate
        </button>
      </div>

      <!-- Analysis Request Button -->
      <button
        v-if="!analysis && !loading"
        @click="requestAnalysis"
        class="w-full px-6 py-3 bg-gradient-to-r from-purple-600 to-blue-600 text-white rounded-lg hover:from-purple-700 hover:to-blue-700 transition font-medium flex items-center justify-center gap-2"
      >
        <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
          <path
            d="M11 3a1 1 0 10-2 0v1a1 1 0 102 0V3zM15.657 5.757a1 1 0 00-1.414-1.414l-.707.707a1 1 0 101.414 1.414l.707-.707zM18 10a1 1 0 01-1 1h-1a1 1 0 110-2h1a1 1 0 011 1zM15.657 14.243a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414l.707.707zM11 17a1 1 0 102 0v-1a1 1 0 10-2 0v1zM5.757 15.657a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414l-.707.707zM2 10a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.757 4.343a1 1 0 011.414 1.414l-.707.707A1 1 0 015.05 5.05l.707-.707z"
          />
        </svg>
        Get AI Analysis
      </button>

      <!-- Loading State -->
      <div v-if="loading" class="flex items-center justify-center gap-3 py-8">
        <svg class="animate-spin h-6 w-6 text-purple-600" fill="none" viewBox="0 0 24 24">
          <circle
            class="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            stroke-width="4"
          />
          <path
            class="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          />
        </svg>
        <span class="text-gray-700">Analyzing with Gemini AI...</span>
      </div>

      <!-- Error State -->
      <div v-if="error" class="p-4 bg-red-50 border border-red-300 rounded-lg">
        <p class="text-red-800 text-sm">{{ error }}</p>
      </div>
    </div>

    <!-- Analysis Results -->
    <div v-if="analysis" class="space-y-4">
      <!-- Severity Badge -->
      <div class="bg-white rounded-lg shadow-md p-6">
        <div class="flex items-center justify-between mb-4">
          <p class="text-sm text-gray-600">Assessment</p>
          <span
            class="px-4 py-2 rounded-full text-white font-semibold"
            :class="getSeverityColor(analysis.severity)"
          >
            {{ analysis.severity.toUpperCase() }}
          </span>
        </div>

        <p class="text-gray-900 text-lg">{{ analysis.summary }}</p>
      </div>

      <!-- Root Causes -->
      <div v-if="analysis.root_causes.length > 0" class="bg-white rounded-lg shadow-md p-6">
        <h4 class="font-semibold text-gray-900 mb-3 flex items-center gap-2">
          <span class="text-orange-600">⚡</span> Root Causes
        </h4>
        <ul class="space-y-2">
          <li
            v-for="(cause, idx) in analysis.root_causes"
            :key="idx"
            class="flex items-start gap-3 text-gray-700"
          >
            <span class="text-orange-500 font-bold mt-1">•</span>
            <span>{{ cause }}</span>
          </li>
        </ul>
      </div>

      <!-- Recommendations -->
      <div v-if="analysis.recommendations.length > 0" class="bg-white rounded-lg shadow-md p-6">
        <h4 class="font-semibold text-gray-900 mb-3 flex items-center gap-2">
          <span class="text-green-600">✓</span> Recommended Actions
        </h4>
        <ul class="space-y-2">
          <li
            v-for="(rec, idx) in analysis.recommendations"
            :key="idx"
            class="flex items-start gap-3 text-gray-700"
          >
            <span class="text-green-500 font-bold mt-1">•</span>
            <span>{{ rec }}</span>
          </li>
        </ul>
      </div>

      <!-- Copy Analysis Button -->
      <div class="flex justify-center">
        <button
          @click="copyAnalysis"
          class="px-4 py-2 text-sm bg-gray-100 text-gray-800 rounded hover:bg-gray-200 transition"
        >
          📋 Copy Analysis
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useDiffStore } from '../stores/diffStore'
import { api } from '../services/api'

interface Analysis {
  summary: string
  severity: string
  root_causes: string[]
  recommendations: string[]
}

const diffStore = useDiffStore()

const analysis = ref<Analysis | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)

const getSeverityColor = (severity: string): string => {
  switch (severity.toLowerCase()) {
    case 'critical':
      return 'bg-red-600'
    case 'high':
      return 'bg-orange-600'
    case 'medium':
      return 'bg-yellow-600'
    case 'low':
      return 'bg-green-600'
    default:
      return 'bg-gray-600'
  }
}

const requestAnalysis = async () => {
  if (!diffStore.diffResult) return

  loading.value = true
  error.value = null

  try {
    const response = await api.client.post('/api/ai/analyze', {
      diff_result: diffStore.diffResult,
    })
    analysis.value = response.data
  } catch (err: any) {
    const message = err.response?.data?.detail || 'Failed to get AI analysis'
    error.value = message
    console.error('Analysis error:', err)
  } finally {
    loading.value = false
  }
}

const regenerateAnalysis = async () => {
  analysis.value = null
  await requestAnalysis()
}

const copyAnalysis = () => {
  if (!analysis.value) return

  const text = `AI Analysis Summary
=====================

Assessment: ${analysis.value.severity.toUpperCase()}

Summary: ${analysis.value.summary}

Root Causes:
${analysis.value.root_causes.map((c) => `• ${c}`).join('\n')}

Recommended Actions:
${analysis.value.recommendations.map((r) => `• ${r}`).join('\n')}`

  navigator.clipboard.writeText(text).then(() => {
    // Show toast
    const msg = document.createElement('div')
    msg.textContent = '✓ Copied to clipboard'
    msg.className =
      'fixed bottom-4 right-4 bg-green-600 text-white px-4 py-2 rounded shadow-lg'
    document.body.appendChild(msg)
    setTimeout(() => msg.remove(), 2000)
  })
}
</script>
