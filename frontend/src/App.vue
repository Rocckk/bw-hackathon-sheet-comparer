<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
    <header class="bg-white shadow">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div class="flex items-center justify-between">
          <div>
            <h1 class="text-3xl font-bold text-gray-900">Spreadsheet Comparer</h1>
            <p class="text-gray-600 text-sm mt-1">AI-Powered Sheet Analysis & Diff</p>
          </div>
          <div class="text-sm text-gray-500">
            v0.1.0
          </div>
        </div>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div class="bg-white rounded-lg shadow-md p-8">
        <h2 class="text-2xl font-semibold text-gray-900 mb-6">Welcome to Spreadsheet Comparer</h2>
        <p class="text-gray-700 mb-4">
          Upload two spreadsheets (Excel, CSV, or ODS files) to compare them side-by-side and get AI-powered insights.
        </p>
        <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 mt-6">
          <p class="text-blue-900 text-sm">
            <strong>Coming Soon:</strong> Upload interface, diff viewer, and AI analysis features are being built.
          </p>
        </div>
      </div>
    </main>

    <footer class="bg-white border-t border-gray-200 mt-12">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <p class="text-center text-gray-600 text-sm">
          Spreadsheet Comparer &copy; 2026 - Built with Vue 3 + FastAPI
        </p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
</script>

<style scoped>
</style>
