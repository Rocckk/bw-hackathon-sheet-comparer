import axios, { AxiosInstance } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5555'

interface UploadResponse {
  session_id: string
  file1_name: string
  file2_name: string
  message: string
}

interface DiffResult {
  sheet1_name: string
  sheet2_name: string
  rows: DiffRow[]
  stats: DiffStats
  comparison_timestamp: string
}

interface DiffRow {
  row_number: number
  row_status: 'matched' | 'inserted' | 'deleted'
  cells: CellChange[]
  change_count: number
}

interface CellChange {
  col: number
  col_name: string | null
  before: string | null
  after: string | null
  change_type: 'added' | 'removed' | 'modified' | 'unchanged'
}

interface DiffStats {
  total_rows: number
  matched_rows: number
  inserted_rows: number
  deleted_rows: number
  total_changes: number
  changed_rows: number
  percent_changed: number
}

class ApiService {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    })
  }

  async health(): Promise<{ status: string }> {
    const response = await this.client.get('/health')
    return response.data
  }

  async uploadFiles(file1: File, file2: File): Promise<UploadResponse> {
    const formData = new FormData()
    formData.append('file1', file1)
    formData.append('file2', file2)

    const response = await this.client.post<UploadResponse>('/api/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  }

  async compareFiles(sessionId: string): Promise<DiffResult> {
    const response = await this.client.post<DiffResult>('/api/compare', {
      session_id: sessionId,
    })
    return response.data
  }

  async getSupportedFormats(): Promise<{
    supported_formats: string[]
    max_file_size_mb: number
  }> {
    const response = await this.client.get('/api/upload/formats')
    return response.data
  }
}

export const api = new ApiService()
export type { UploadResponse, DiffResult, DiffRow, CellChange, DiffStats }
