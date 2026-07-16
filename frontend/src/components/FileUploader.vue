<template>
  <div class="w-full">
    <!-- Upload Section -->
    <div class="bg-white rounded-lg shadow-md p-8 mb-6">
      <h2 class="text-2xl font-semibold text-gray-900 mb-2">Upload Spreadsheets</h2>
      <p class="text-gray-600 mb-6">
        Select two spreadsheet files to compare. Supported formats: Excel (.xlsx), CSV, ODS
      </p>

      <!-- File Input Area -->
      <div
        @dragover="dragOver = true"
        @dragleave="dragOver = false"
        @drop="handleDrop"
        class="border-2 border-dashed rounded-lg p-8 text-center transition"
        :class="dragOver ? 'border-blue-500 bg-blue-50' : 'border-gray-300'"
      >
        <input
          ref="fileInput1"
          type="file"
          accept=".xlsx,.csv,.ods"
          @change="handleFileSelect1"
          class="hidden"
        />
        <input
          ref="fileInput2"
          type="file"
          accept=".xlsx,.csv,.ods"
          @change="handleFileSelect2"
          class="hidden"
        />

        <svg
          class="mx-auto h-12 w-12 text-gray-400 mb-4"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M12 4v16m8-8H4"
          />
        </svg>

        <p class="text-gray-700 mb-2">
          Drag and drop your files here, or click to select
        </p>
        <p class="text-sm text-gray-500">
          Maximum file size: {{ maxFileSizeMb }}MB per file
        </p>

        <div class="mt-4 flex gap-4 justify-center">
          <button
            @click="() => fileInput1?.click()"
            class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
          >
            Choose File 1
          </button>
          <button
            @click="() => fileInput2?.click()"
            class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
          >
            Choose File 2
          </button>
        </div>
      </div>

      <!-- Selected Files Display -->
      <div v-if="file1 || file2" class="mt-6 grid grid-cols-2 gap-4">
        <!-- File 1 -->
        <div
          class="p-4 rounded-lg border"
          :class="file1 ? 'border-green-300 bg-green-50' : 'border-gray-200 bg-gray-50'"
        >
          <p class="text-sm text-gray-600 mb-1">File 1</p>
          <p v-if="file1" class="font-medium text-gray-900 truncate">
            {{ file1.name }}
          </p>
          <p v-else class="text-gray-500 italic">No file selected</p>
          <p v-if="file1" class="text-xs text-gray-500 mt-1">
            {{ formatFileSize(file1.size) }}
          </p>
        </div>

        <!-- File 2 -->
        <div
          class="p-4 rounded-lg border"
          :class="file2 ? 'border-green-300 bg-green-50' : 'border-gray-200 bg-gray-50'"
        >
          <p class="text-sm text-gray-600 mb-1">File 2</p>
          <p v-if="file2" class="font-medium text-gray-900 truncate">
            {{ file2.name }}
          </p>
          <p v-else class="text-gray-500 italic">No file selected</p>
          <p v-if="file2" class="text-xs text-gray-500 mt-1">
            {{ formatFileSize(file2.size) }}
          </p>
        </div>
      </div>

      <!-- Error Messages -->
      <div v-if="errorMessage" class="mt-4 p-4 bg-red-50 border border-red-300 rounded-lg">
        <p class="text-red-800 text-sm">{{ errorMessage }}</p>
      </div>

      <!-- Compare Button -->
      <div class="mt-6 flex gap-4">
        <button
          @click="compareFiles"
          :disabled="!canCompare || uploading"
          class="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <span v-if="uploading" class="flex items-center gap-2">
            <svg class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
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
            Processing...
          </span>
          <span v-else> Compare Files </span>
        </button>

        <button
          v-if="file1 || file2"
          @click="clearFiles"
          :disabled="uploading"
          class="px-6 py-2 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300 transition disabled:opacity-50"
        >
          Clear
        </button>
      </div>

      <!-- Upload Progress -->
      <div v-if="uploadProgress > 0 && uploadProgress < 100" class="mt-4">
        <div class="flex items-center justify-between mb-2">
          <span class="text-sm text-gray-600">Uploading...</span>
          <span class="text-sm font-medium text-gray-900">{{ uploadProgress }}%</span>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-2">
          <div
            class="bg-blue-600 h-2 rounded-full transition-all"
            :style="{ width: uploadProgress + '%' }"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useDiffStore } from '../stores/diffStore'
import { api } from '../services/api'

const diffStore = useDiffStore()

const file1 = ref<File | null>(null)
const file2 = ref<File | null>(null)
const dragOver = ref(false)
const uploading = ref(false)
const uploadProgress = ref(0)
const errorMessage = ref<string | null>(null)
const maxFileSizeMb = ref(10)

const fileInput1 = ref<HTMLInputElement>()
const fileInput2 = ref<HTMLInputElement>()

const canCompare = computed(() => file1.value && file2.value)

const handleFileSelect1 = (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files?.[0]) {
    file1.value = target.files[0]
    errorMessage.value = null
  }
}

const handleFileSelect2 = (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files?.[0]) {
    file2.value = target.files[0]
    errorMessage.value = null
  }
}

const handleDrop = (event: DragEvent) => {
  event.preventDefault()
  dragOver.value = false

  const files = event.dataTransfer?.files
  if (!files) return

  const fileArray = Array.from(files)
  if (fileArray.length >= 1 && !file1.value) {
    file1.value = fileArray[0]
  }
  if (fileArray.length >= 2 && !file2.value) {
    file2.value = fileArray[1]
  } else if (fileArray.length >= 2) {
    file2.value = fileArray[1]
  }
}

const validateFiles = (): boolean => {
  errorMessage.value = null

  if (!file1.value || !file2.value) {
    errorMessage.value = 'Please select both files'
    return false
  }

  const validExtensions = ['.xlsx', '.csv', '.ods']
  for (const file of [file1.value, file2.value]) {
    const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase()
    if (!validExtensions.includes(ext)) {
      errorMessage.value = `Invalid file format: ${file.name}. Supported: Excel, CSV, ODS`
      return false
    }

    if (file.size > maxFileSizeMb.value * 1024 * 1024) {
      errorMessage.value = `File too large: ${file.name}. Max ${maxFileSizeMb.value}MB`
      return false
    }
  }

  return true
}

const compareFiles = async () => {
  if (!validateFiles()) return

  uploading.value = true
  uploadProgress.value = 0
  errorMessage.value = null
  diffStore.clearError()

  try {
    // Upload files
    uploadProgress.value = 30
    const uploadResponse = await api.uploadFiles(file1.value!, file2.value!)
    diffStore.setSessionId(uploadResponse.session_id)

    uploadProgress.value = 60
    // Compare files
    const diffResult = await api.compareFiles(uploadResponse.session_id)

    uploadProgress.value = 100
    diffStore.setDiffResult(diffResult)

    // Reset form
    setTimeout(() => {
      clearFiles()
      uploadProgress.value = 0
    }, 500)
  } catch (error: any) {
    const message =
      error.response?.data?.detail || error.message || 'Failed to compare files'
    errorMessage.value = message
    diffStore.setError(message)
  } finally {
    uploading.value = false
    uploadProgress.value = 0
  }
}

const clearFiles = () => {
  file1.value = null
  file2.value = null
  errorMessage.value = null
  if (fileInput1.value) fileInput1.value.value = ''
  if (fileInput2.value) fileInput2.value.value = ''
}

const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i]
}
</script>
