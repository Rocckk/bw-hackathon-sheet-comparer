import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { DiffResult } from '../services/api'

export const useDiffStore = defineStore('diff', () => {
  // State
  const diffResult = ref<DiffResult | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const sessionId = ref<string | null>(null)

  // Computed
  const hasResult = computed(() => diffResult.value !== null)
  const totalChanges = computed(() => diffResult.value?.stats.total_changes ?? 0)
  const percentChanged = computed(() => diffResult.value?.stats.percent_changed ?? 0)

  // Methods
  const setDiffResult = (result: DiffResult) => {
    diffResult.value = result
    error.value = null
  }

  const setLoading = (value: boolean) => {
    loading.value = value
  }

  const setError = (message: string) => {
    error.value = message
    loading.value = false
  }

  const setSessionId = (id: string) => {
    sessionId.value = id
  }

  const clearResult = () => {
    diffResult.value = null
    error.value = null
    sessionId.value = null
  }

  const clearError = () => {
    error.value = null
  }

  return {
    // State
    diffResult,
    loading,
    error,
    sessionId,
    // Computed
    hasResult,
    totalChanges,
    percentChanged,
    // Methods
    setDiffResult,
    setLoading,
    setError,
    setSessionId,
    clearResult,
    clearError,
  }
})
