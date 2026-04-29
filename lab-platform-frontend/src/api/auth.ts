import { httpGet, httpPost } from './request'
import { clearAuthStorage, getAuthStorage, saveAuthStorage } from '@/utils/storage'
import type { AppRole, AuthStorageData } from '@/types/api'
import { bootstrapAppAfterLogin } from './bootstrap'

export interface LoginPayload {
  username: string
  password: string
  roleHint?: AppRole
}

interface LoginRawResult {
  token?: string
  access_token?: string
  accessToken?: string
  refresh_token?: string
  refreshToken?: string
  username?: string
  user_name?: string
  realName?: string
  real_name?: string
  role?: AppRole
}

export interface LoginResult extends AuthStorageData {}

function normalizeLoginResult(raw: LoginRawResult, payload: LoginPayload): LoginResult {
  const token = raw.token || raw.access_token || raw.accessToken || ''
  const refreshToken = raw.refresh_token || raw.refreshToken
  const username = raw.username || raw.user_name || payload.username
  const realName = raw.realName || raw.real_name
  const role = raw.role || payload.roleHint || 'student'

  if (!token) {
    throw new Error('登录返回中缺少 token')
  }

  return {
    token,
    refreshToken,
    username,
    realName,
    role,
  }
}

export async function login(payload: LoginPayload): Promise<LoginResult> {
  const raw = await httpPost<LoginRawResult>('/v1/login', {
    username: payload.username,
    password: payload.password,
  })

  const baseResult = normalizeLoginResult(raw, payload)

  saveAuthStorage(baseResult)

  const bootstrapResult = await bootstrapAppAfterLogin(baseResult.role, {
    token: baseResult.token,
    refreshToken: baseResult.refreshToken,
    username: baseResult.username,
    realName: baseResult.realName,
  })

  return {
    token: baseResult.token,
    refreshToken: baseResult.refreshToken,
    username: bootstrapResult.userInfo.username || baseResult.username,
    realName: bootstrapResult.userInfo.username || baseResult.realName,
    role: bootstrapResult.role,
    roleName: bootstrapResult.roleName,
    userId: bootstrapResult.userInfo.id,
    orgId: bootstrapResult.currentOrgId,
    orgName: bootstrapResult.currentOrgName,
    spaceId: bootstrapResult.currentSpaceId,
    spaceName: bootstrapResult.currentSpaceName,
  }
}

export async function logout() {
  try {
    await httpPost('/v1/logout', {})
  } finally {
    clearAuthStorage()
  }
}

export async function refreshToken() {
  const auth = getAuthStorage()

  if (!auth?.refreshToken) {
    throw new Error('缺少 refresh token')
  }

  const raw = await httpPost<LoginRawResult>('/v1/refresh_token', {
    refresh_token: auth.refreshToken,
  })

  const result = normalizeLoginResult(raw, {
    username: auth.username,
    password: '',
    roleHint: auth.role,
  })

  saveAuthStorage(result)
  return result
}

export function getCurrentUserFromStorage() {
  return getAuthStorage()
}

export async function getCurrentUser() {
  return httpGet<AuthStorageData>('/v1/current_user')
}
