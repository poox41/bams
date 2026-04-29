export type AppRole = 'student' | 'admin'

export interface AuthStorageData {
  token: string
  refreshToken?: string
  role: AppRole
  roleName?: string
  username: string
  realName?: string
  userId?: string
  orgId?: string
  orgName?: string
  spaceId?: string
  spaceName?: string
}

export interface ApiEnvelope<T = unknown> {
  code?: number
  status?: number | string
  success?: boolean
  is_success?: boolean
  msg?: string
  message?: string
  data?: T
  content?: T
  results?: T
  items?: T
  http_status_code?: number
}

export interface PageQuery {
  page?: number
  pageSize?: number
  keyword?: string
}

export interface PageResult<T> {
  list: T[]
  total: number
}

export interface OptionItem {
  label: string
  value: string
}
