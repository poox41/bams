import { httpGet } from './request'
import { saveAuthStorage } from '@/utils/storage'
import { appConfig } from '@/config/app-config'
import type { AppRole } from '@/types/api'

export interface UserInfoResult {
  company_name: string
  is_frozen: boolean
  timezone: string
  agreement: boolean
  phone_number: string
  username: string
  locale: string
  created_at: number
  updated_at: number
  email: string
  platform_role: string
  oauth2_info_completed: boolean
  enabled: boolean
  id: string
}

export interface SpaceChildItem {
  id: string
  short_name: string
}

export interface OrganizationSpaceItem {
  id: string
  short_name: string
  spaces: SpaceChildItem[]
}

export interface SpaceUserItem {
  role_name: string
  username: string
  id: string
  role_id: number
}

export interface SpaceUsersResult {
  total_count: number
  current_page: number
  total_page: number
  data: SpaceUserItem[]
}

export interface BootstrapResult {
  userInfo: UserInfoResult
  orgSpaces: OrganizationSpaceItem[]
  currentOrgId: string
  currentSpaceId: string
  role: AppRole
  roleName: string
}

export async function getUserInfo() {
  return httpGet<UserInfoResult>('/v1/user/info')
}

export async function getOrganizationSpaces() {
  return httpGet<OrganizationSpaceItem[]>('/v1/organizations/spaces')
}

export async function getSpaceUsers(orgId: string, spaceId: string) {
  return httpGet<SpaceUsersResult>(
    `/v1/organizations/${orgId}/spaces/${spaceId}/users`,
    {
      params: {
        limit: 100,
        page: 1,
        name: '',
        search_mode: 'like',
      },
    },
  )
}

function pickContextFromSpaces(orgSpaces: OrganizationSpaceItem[]) {
  for (const org of orgSpaces) {
    if (org.spaces && org.spaces.length > 0) {
      return {
        currentOrgId: org.id,
        currentSpaceId: org.spaces[0].id,
      }
    }
  }

  return {
    currentOrgId: '',
    currentSpaceId: '',
  }
}

function resolveCurrentContext(orgSpaces: OrganizationSpaceItem[]) {
  if (
    appConfig.forceContext &&
    appConfig.defaultOrgId &&
    appConfig.defaultSpaceId
  ) {
    return {
      currentOrgId: appConfig.defaultOrgId,
      currentSpaceId: appConfig.defaultSpaceId,
    }
  }

  return pickContextFromSpaces(orgSpaces)
}

function mapRoleNameToAppRole(roleName?: string): AppRole {
  const normalized = (roleName || '').toLowerCase()

  if (normalized === 'student') {
    return 'student'
  }

  if (
    normalized === 'teacher' ||
    normalized === 'admin' ||
    normalized === 'owner' ||
    normalized === 'manager'
  ) {
    return 'admin'
  }

  return 'student'
}

export async function bootstrapAppAfterLogin(
  fallbackRole: AppRole = 'student',
  authTokenData?: {
    token: string
    refreshToken?: string
    username: string
    realName?: string
  },
) {
  const userInfo = await getUserInfo()
  const orgSpaces = await getOrganizationSpaces()

  const { currentOrgId, currentSpaceId } = resolveCurrentContext(orgSpaces)

  let roleName = ''
  let role: AppRole = fallbackRole

  if (currentOrgId && currentSpaceId) {
    try {
      const usersResult = await getSpaceUsers(currentOrgId, currentSpaceId)

      const currentUser = usersResult.data.find(
        (item) => item.username === userInfo.username,
      )

      if (currentUser?.role_name) {
        roleName = currentUser.role_name
        role = mapRoleNameToAppRole(currentUser.role_name)
      }
    } catch (error) {
      console.warn('获取 space 用户角色失败，先使用 fallbackRole', error)
      role = fallbackRole
    }
  }

  if (authTokenData) {
    saveAuthStorage({
      token: authTokenData.token,
      refreshToken: authTokenData.refreshToken,
      username: userInfo.username || authTokenData.username,
      realName: userInfo.username || authTokenData.realName,
      role,
      roleName,
      userId: userInfo.id,
      orgId: currentOrgId,
      spaceId: currentSpaceId,
    })
  }

  return {
    userInfo,
    orgSpaces,
    currentOrgId,
    currentSpaceId,
    role,
    roleName,
  } as BootstrapResult
}
