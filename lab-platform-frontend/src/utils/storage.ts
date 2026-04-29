import type { AppRole, AuthStorageData } from '@/types/api'

const TOKEN_KEY = 'lab_token'
const REFRESH_TOKEN_KEY = 'lab_refresh_token'
const ROLE_KEY = 'lab_role'
const ROLE_NAME_KEY = 'lab_role_name'
const USERNAME_KEY = 'lab_username'
const REALNAME_KEY = 'lab_realname'
const USER_ID_KEY = 'lab_user_id'
const ORG_ID_KEY = 'lab_org_id'
const ORG_NAME_KEY = 'lab_org_name'
const SPACE_ID_KEY = 'lab_space_id'
const SPACE_NAME_KEY = 'lab_space_name'

export function saveAuthStorage(data: AuthStorageData) {
  localStorage.setItem(TOKEN_KEY, data.token)
  localStorage.setItem(ROLE_KEY, data.role)
  localStorage.setItem(USERNAME_KEY, data.username)

  if (data.refreshToken) {
    localStorage.setItem(REFRESH_TOKEN_KEY, data.refreshToken)
  } else {
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  }

  if (data.realName) {
    localStorage.setItem(REALNAME_KEY, data.realName)
  } else {
    localStorage.removeItem(REALNAME_KEY)
  }

  if (data.roleName) {
    localStorage.setItem(ROLE_NAME_KEY, data.roleName)
  } else {
    localStorage.removeItem(ROLE_NAME_KEY)
  }

  if (data.userId) {
    localStorage.setItem(USER_ID_KEY, data.userId)
  } else {
    localStorage.removeItem(USER_ID_KEY)
  }

  if (data.orgId) {
    localStorage.setItem(ORG_ID_KEY, data.orgId)
  } else {
    localStorage.removeItem(ORG_ID_KEY)
  }

  if (data.orgName) {
    localStorage.setItem(ORG_NAME_KEY, data.orgName)
  } else {
    localStorage.removeItem(ORG_NAME_KEY)
  }

  if (data.spaceId) {
    localStorage.setItem(SPACE_ID_KEY, data.spaceId)
  } else {
    localStorage.removeItem(SPACE_ID_KEY)
  }

  if (data.spaceName) {
    localStorage.setItem(SPACE_NAME_KEY, data.spaceName)
  } else {
    localStorage.removeItem(SPACE_NAME_KEY)
  }
}

export function clearAuthStorage() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(REFRESH_TOKEN_KEY)
  localStorage.removeItem(ROLE_KEY)
  localStorage.removeItem(ROLE_NAME_KEY)
  localStorage.removeItem(USERNAME_KEY)
  localStorage.removeItem(REALNAME_KEY)
  localStorage.removeItem(USER_ID_KEY)
  localStorage.removeItem(ORG_ID_KEY)
  localStorage.removeItem(ORG_NAME_KEY)
  localStorage.removeItem(SPACE_ID_KEY)
  localStorage.removeItem(SPACE_NAME_KEY)
}

export function getAccessToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function getRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_TOKEN_KEY)
}

export function getUserRole(): AppRole | null {
  const role = localStorage.getItem(ROLE_KEY)
  return role === 'student' || role === 'admin' ? role : null
}

export function getRoleName(): string {
  return localStorage.getItem(ROLE_NAME_KEY) || ''
}

export function getUsername(): string {
  return localStorage.getItem(USERNAME_KEY) || ''
}

export function getRealName(): string {
  return localStorage.getItem(REALNAME_KEY) || ''
}

export function getUserId(): string {
  return localStorage.getItem(USER_ID_KEY) || ''
}

export function getOrgId(): string {
  return localStorage.getItem(ORG_ID_KEY) || ''
}

export function getOrgName(): string {
  return localStorage.getItem(ORG_NAME_KEY) || ''
}

export function getSpaceId(): string {
  return localStorage.getItem(SPACE_ID_KEY) || ''
}

export function getSpaceName(): string {
  return localStorage.getItem(SPACE_NAME_KEY) || ''
}

export function getAuthStorage(): AuthStorageData | null {
  const token = getAccessToken()
  const role = getUserRole()
  const username = getUsername()

  if (!token || !role || !username) {
    return null
  }

  return {
    token,
    refreshToken: getRefreshToken() || undefined,
    role,
    roleName: getRoleName() || undefined,
    username,
    realName: getRealName() || undefined,
    userId: getUserId() || undefined,
    orgId: getOrgId() || undefined,
    orgName: getOrgName() || undefined,
    spaceId: getSpaceId() || undefined,
    spaceName: getSpaceName() || undefined,
  }
}
