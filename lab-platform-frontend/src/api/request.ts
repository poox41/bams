import axios, { AxiosError, type AxiosRequestConfig } from 'axios'
import { clearAuthStorage, getAccessToken } from '@/utils/storage'
import type { ApiEnvelope } from '@/types/api'

const service = axios.create({
  baseURL: import.meta.env.VITE_API_PREFIX || '/api',
  timeout: 20000,
})

service.interceptors.request.use((config) => {
  const token = getAccessToken()

  if (token) {
    config.headers = config.headers ?? {}
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

service.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiEnvelope>) => {
    const status = error.response?.status
    const serverMsg =
      error.response?.data?.msg ||
      error.response?.data?.message ||
      error.message ||
      '请求失败'

    if (status === 401) {
      clearAuthStorage()
    }

    return Promise.reject(new Error(serverMsg))
  },
)

function isSuccess(payload: Record<string, unknown>): boolean {
  if (typeof payload.is_success === 'boolean') return payload.is_success
  if (typeof payload.success === 'boolean') return payload.success
  if (typeof payload.code === 'number') return payload.code === 0 || payload.code === 200
  if (typeof payload.status === 'number') return payload.status === 0 || payload.status === 200
  if (typeof payload.status === 'string') {
    return payload.status === '0' || payload.status === '200' || payload.status === 'success'
  }
  if (typeof payload.http_status_code === 'number') {
    return payload.http_status_code >= 200 && payload.http_status_code < 400
  }
  return true
}

function unwrapResponse<T>(payload: ApiEnvelope<T> | T): T {
  if (
    payload &&
    typeof payload === 'object' &&
    !Array.isArray(payload)
  ) {
    const obj = payload as Record<string, unknown>

    const hasEnvelopeFlag =
      'code' in obj ||
      'status' in obj ||
      'success' in obj ||
      'is_success' in obj ||
      'http_status_code' in obj ||
      'msg' in obj ||
      'message' in obj

    // 只有“看起来像统一响应包裹体”时，才去拆 content/data/results/items
    if (hasEnvelopeFlag) {
      if (!isSuccess(obj)) {
        throw new Error(String(obj.msg || obj.message || '请求失败'))
      }

      if ('content' in obj && obj.content !== undefined) {
        return obj.content as T
      }

      if ('data' in obj && obj.data !== undefined) {
        return obj.data as T
      }

      if ('results' in obj && obj.results !== undefined) {
        return obj.results as T
      }

      if ('items' in obj && obj.items !== undefined) {
        return obj.items as T
      }
    }
  }

  return payload as T
}


export async function httpGet<T>(url: string, config?: AxiosRequestConfig) {
  const response = await service.get<ApiEnvelope<T> | T>(url, config)
  return unwrapResponse<T>(response.data)
}

export async function httpPost<T>(url: string, data?: unknown, config?: AxiosRequestConfig) {
  const response = await service.post<ApiEnvelope<T> | T>(url, data, config)
  return unwrapResponse<T>(response.data)
}

export async function httpPut<T>(url: string, data?: unknown, config?: AxiosRequestConfig) {
  const response = await service.put<ApiEnvelope<T> | T>(url, data, config)
  return unwrapResponse<T>(response.data)
}

export async function httpPatch<T>(url: string, data?: unknown, config?: AxiosRequestConfig) {
  const response = await service.patch<ApiEnvelope<T> | T>(url, data, config)
  return unwrapResponse<T>(response.data)
}

export async function httpDelete<T>(url: string, config?: AxiosRequestConfig) {
  const response = await service.delete<ApiEnvelope<T> | T>(url, config)
  return unwrapResponse<T>(response.data)
}

export default service
