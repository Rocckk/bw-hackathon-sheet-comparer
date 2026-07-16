<template>
  <div v-if="diffStore.hasResult" class="w-full">
    <!-- Summary Stats -->
    <div class="grid grid-cols-4 gap-4 mb-6">
      <div class="bg-white rounded-lg shadow p-4">
        <p class="text-gray-600 text-sm">Total Rows</p>
        <p class="text-3xl font-bold text-gray-900">{{ diffStore.diffResult?.stats.total_rows }}</p>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <p class="text-gray-600 text-sm">Changed Rows</p>
        <p class="text-3xl font-bold text-orange-600">
          {{ diffStore.diffResult?.stats.changed_rows }}
        </p>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <p class="text-gray-600 text-sm">Total Changes</p>
        <p class="text-3xl font-bold text-red-600">{{ diffStore.totalChanges }}</p>
      </div>
      <div class="bg-white rounded-lg shadow p-4">
        <p class="text-gray-600 text-sm">Change %</p>
        <p class="text-3xl font-bold text-blue-600">
          {{ diffStore.percentChanged.toFixed(1) }}%
        </p>
      </div>
    </div>

    <!-- File Names Header -->
    <div class="bg-white rounded-lg shadow-md mb-2 p-4">
      <div class="grid grid-cols-2 gap-4">
        <div>
          <p class="text-sm text-gray-600">Original File</p>
          <p class="font-semibold text-gray-900">{{ diffStore.diffResult?.sheet1_name }}</p>
        </div>
        <div>
          <p class="text-sm text-gray-600">Modified File</p>
          <p class="font-semibold text-gray-900">{{ diffStore.diffResult?.sheet2_name }}</p>
        </div>
      </div>
    </div>

    <!-- Diff Table -->
    <div class="bg-white rounded-lg shadow-md overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full border-collapse text-sm">
          <thead class="bg-gray-100 border-b">
            <tr>
              <th class="w-12 px-3 py-2 text-left text-gray-700 font-semibold">Row</th>
              <th class="w-16 px-3 py-2 text-left text-gray-700 font-semibold">Status</th>
              <th class="flex-1 px-3 py-2 text-left text-gray-700 font-semibold">
                Original
              </th>
              <th class="flex-1 px-3 py-2 text-left text-gray-700 font-semibold">Modified</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="(row, idx) in diffStore.diffResult?.rows"
              :key="idx"
              class="border-b hover:bg-gray-50 transition"
              :class="getRowBgClass(row)"
            >
              <!-- Row Number -->
              <td class="px-3 py-2 text-gray-600 font-medium">
                {{ row.row_number }}
              </td>

              <!-- Status Badge -->
              <td class="px-3 py-2">
                <span
                  class="inline-flex px-2 py-1 rounded text-xs font-semibold"
                  :class="getStatusClass(row.row_status)"
                >
                  {{ row.row_status === 'inserted' ? '+' : row.row_status === 'deleted' ? '−' : '✓' }}
                </span>
              </td>

              <!-- Original Cells -->
              <td class="px-3 py-2">
                <div
                  v-if="row.cells.length > 0"
                  class="space-y-1 text-xs"
                >
                  <div
                    v-for="(cell, cellIdx) in row.cells"
                    :key="cellIdx"
                    class="truncate"
                    :title="cell.before || ''"
                  >
                    <span
                      v-if="cell.before"
                      class="px-1 rounded"
                      :class="getCellClass(cell.change_type, 'before')"
                    >
                      {{ cell.before }}
                    </span>
                  </div>
                </div>
                <span v-else class="text-gray-400 italic">—</span>
              </td>

              <!-- Modified Cells -->
              <td class="px-3 py-2">
                <div
                  v-if="row.cells.length > 0"
                  class="space-y-1 text-xs"
                >
                  <div
                    v-for="(cell, cellIdx) in row.cells"
                    :key="cellIdx"
                    class="truncate"
                    :title="cell.after || ''"
                  >
                    <span
                      v-if="cell.after"
                      class="px-1 rounded"
                      :class="getCellClass(cell.change_type, 'after')"
                    >
                      {{ cell.after }}
                    </span>
                  </div>
                </div>
                <span v-else class="text-gray-400 italic">—</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Legend -->
    <div class="mt-6 bg-white rounded-lg shadow p-4">
      <p class="text-sm font-semibold text-gray-900 mb-3">Change Legend</p>
      <div class="grid grid-cols-4 gap-4">
        <div class="flex items-center gap-2">
          <div class="w-4 h-4 bg-green-200 rounded border border-green-400"></div>
          <span class="text-sm text-gray-700">Added</span>
        </div>
        <div class="flex items-center gap-2">
          <div class="w-4 h-4 bg-red-200 rounded border border-red-400"></div>
          <span class="text-sm text-gray-700">Removed</span>
        </div>
        <div class="flex items-center gap-2">
          <div class="w-4 h-4 bg-yellow-200 rounded border border-yellow-400"></div>
          <span class="text-sm text-gray-700">Modified</span>
        </div>
        <div class="flex items-center gap-2">
          <div class="w-4 h-4 bg-white rounded border border-gray-300"></div>
          <span class="text-sm text-gray-700">Unchanged</span>
        </div>
      </div>
    </div>
  </div>

  <!-- No Results -->
  <div v-else class="text-center py-12">
    <svg class="mx-auto h-12 w-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
    </svg>
    <p class="text-gray-600">Upload and compare spreadsheets to see results</p>
  </div>
</template>

<script setup lang="ts">
import { useDiffStore } from '../stores/diffStore'
import type { DiffRow, CellChange } from '../services/api'

const diffStore = useDiffStore()

const getRowBgClass = (row: DiffRow): string => {
  switch (row.row_status) {
    case 'inserted':
      return 'bg-green-50'
    case 'deleted':
      return 'bg-red-50'
    default:
      return row.change_count > 0 ? 'bg-yellow-50' : ''
  }
}

const getStatusClass = (status: string): string => {
  switch (status) {
    case 'inserted':
      return 'bg-green-200 text-green-800'
    case 'deleted':
      return 'bg-red-200 text-red-800'
    case 'matched':
      return 'bg-blue-200 text-blue-800'
    default:
      return 'bg-gray-200 text-gray-800'
  }
}

const getCellClass = (changeType: string, position: 'before' | 'after'): string => {
  switch (changeType) {
    case 'added':
      return 'bg-green-200 border border-green-400'
    case 'removed':
      return 'bg-red-200 border border-red-400'
    case 'modified':
      return 'bg-yellow-200 border border-yellow-400'
    default:
      return 'bg-white border border-gray-200'
  }
}
</script>
