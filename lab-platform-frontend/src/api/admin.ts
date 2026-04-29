import { httpGet } from './request'
import { getOrgId, getSpaceId } from '@/utils/storage'
import {
  deleteWorkbench,
  getAlgorithmDevelopmentDetail,
  getWorkbenchDetail,
  listAlgorithmDevelopments,
  mapWorkbenchStatusToLabel,
  stopWorkbench,
  type AlgorithmDevelopmentItem,
  type WorkbenchDetail,
} from './environment'

interface SpaceChildItem {
  id: string
  short_name: string
}

interface OrganizationSpaceItem {
  id: string
  short_name: string
  spaces: SpaceChildItem[]
}

interface SpaceUserItem {
  role_name: string
  username: string
  id: string
  role_id: number
}

interface SpaceUsersResult {
  total_count: number
  current_page: number
  total_page: number
  data: SpaceUserItem[]
}

export interface AdminOverviewSummary {
  currentOrgName: string
  currentSpaceName: string
  teacherCount: number
  studentCount: number
  experimentCount: number
  runningEnvironmentCount: number
}

export interface AdminUserItem {
  id: string
  username: string
  realName: string
  role: 'student' | 'teacher' | 'unknown'
  status: '启用中'
  lastLoginTime: string
}

export interface AdminEnvironmentItem {
  algorithmId: string
  algorithmName: string
  workbenchId: string
  owner: string
  status: string
  statusLabel: string
  resourceText: string
  jupyterUrl: string
  createdAt: string
  updatedAt: string
}

export async function getOrganizationSpaces() {
  return httpGet<OrganizationSpaceItem[]>('/v1/organizations/spaces')
}

export async function getAdminSpaceUsers(orgId: string, spaceId: string) {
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

function buildResourceText(resource?: { cpu: number; gpu: number; memory: number }) {
  if (!resource) return '-'
  return `${resource.cpu}C / ${resource.memory}G / ${resource.gpu}GPU`
}

export async function getAdminOverview(): Promise<AdminOverviewSummary> {
  const orgId = getOrgId()
  const spaceId = getSpaceId()

  if (!orgId || !spaceId) {
    throw new Error('缺少当前 orgId 或 spaceId')
  }

  const [orgSpaces, usersResult, algorithmList] = await Promise.all([
    getOrganizationSpaces(),
    getAdminSpaceUsers(orgId, spaceId),
    listAlgorithmDevelopments(spaceId),
  ])

  let currentOrgName = ''
  let currentSpaceName = ''

  for (const org of orgSpaces) {
    if (org.id === orgId) {
      currentOrgName = org.short_name
      const currentSpace = (org.spaces || []).find((item) => item.id === spaceId)
      if (currentSpace) {
        currentSpaceName = currentSpace.short_name
      }
      break
    }
  }

  const users = usersResult.data || []
  const teacherCount = users.filter((item) => item.role_name === 'teacher').length
  const studentCount = users.filter((item) => item.role_name === 'student').length

  const experiments = algorithmList?.data || []

  const runningDetailList = await Promise.all(
    experiments.map(async (item) => {
      try {
        const detail = await getAlgorithmDevelopmentDetail(spaceId, item.id)

        if (!detail.workbench_id) {
          return { running: false }
        }

        const workbench = await getWorkbenchDetail(spaceId, item.id, detail.workbench_id)
        return {
          running: workbench.workbench_status === 'RUNNING',
        }
      } catch {
        return { running: false }
      }
    }),
  )

  const runningEnvironmentCount = runningDetailList.filter((item) => item.running).length

  return {
    currentOrgName,
    currentSpaceName,
    teacherCount,
    studentCount,
    experimentCount: experiments.length,
    runningEnvironmentCount,
  }
}

export async function getAdminUsers(): Promise<AdminUserItem[]> {
  const orgId = getOrgId()
  const spaceId = getSpaceId()

  if (!orgId || !spaceId) {
    throw new Error('缺少当前 orgId 或 spaceId')
  }

  const result = await getAdminSpaceUsers(orgId, spaceId)

  return (result.data || []).map((item) => ({
    id: item.id,
    username: item.username,
    realName: item.username,
    role:
      item.role_name === 'teacher'
        ? 'teacher'
        : item.role_name === 'student'
          ? 'student'
          : 'unknown',
    status: '启用中',
    lastLoginTime: '-',
  }))
}

export async function getAdminEnvironmentList(): Promise<AdminEnvironmentItem[]> {
  const spaceId = getSpaceId()

  if (!spaceId) {
    throw new Error('缺少当前 spaceId')
  }

  const listResult = await listAlgorithmDevelopments(spaceId)
  const items = listResult?.data || []

  const records = await Promise.all(
    items.map(async (item: AlgorithmDevelopmentItem) => {
      const detail = await getAlgorithmDevelopmentDetail(spaceId, item.id)

      let workbench: WorkbenchDetail | null = null
      if (detail.workbench_id) {
        try {
          workbench = await getWorkbenchDetail(spaceId, item.id, detail.workbench_id)
        } catch {
          workbench = null
        }
      }

      const status = workbench?.workbench_status || detail.workbench_status || 'UNKNOWN'

      return {
        algorithmId: item.id,
        algorithmName: detail.name || item.name || '',
        workbenchId: workbench?.id || detail.workbench_id || '',
        owner: workbench?.username || '-',
        status,
        statusLabel: mapWorkbenchStatusToLabel(status),
        resourceText: buildResourceText(workbench?.container_resource_json),
        jupyterUrl: workbench?.jupyter_url || detail.jupyter_url || '',
        createdAt: workbench?.created_at || detail.created_at || '',
        updatedAt: workbench?.updated_at || detail.updated_at || '',
      } as AdminEnvironmentItem
    }),
  )

  return records.sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)))
}

export async function stopAdminEnvironment(algorithmId: string, workbenchId: string) {
  const spaceId = getSpaceId()
  if (!spaceId) throw new Error('缺少当前 spaceId')
  return stopWorkbench(spaceId, algorithmId, workbenchId)
}

export async function releaseAdminEnvironment(algorithmId: string, workbenchId: string) {
  const spaceId = getSpaceId()
  if (!spaceId) throw new Error('缺少当前 spaceId')
  return deleteWorkbench(spaceId, algorithmId, workbenchId)
}

interface QuotaSpecItem {
  desc: string
  name: string
  cpu: number
  memory: number
  gpu: number
  id: number
}

interface QuotaSpecResponse {
  data: QuotaSpecItem[]
}

export interface AdminTemplateViewItem {
  id: string
  specId: number
  name: string
  type: 'CPU' | 'GPU'
  desc: string
  cpu: string
  memory: string
  gpu: string
  storage: string
}

function normalizeSpecName(item: QuotaSpecItem) {
  const raw = item.name?.trim() || ''

  if (raw === '4C8G0G') return 'CPU 标准环境'
  if (raw === '推理配置') return 'GPU 入门环境'
  if (raw === '4c4g') return 'GPU 基础环境'
  if (raw === '4c8g') return 'GPU 标准环境'
  if (raw === '最小配置') return '轻量实验环境'
  if (raw === '训练配置') return '训练实验环境'

  return raw || `资源模板-${item.id}`
}

function buildSpecDesc(item: QuotaSpecItem) {
  if (item.desc) return item.desc

  if (item.gpu > 0) {
    return '适合深度学习训练、图像识别、目标检测与模型验证等实验场景。'
  }

  return '适合 Python、数据处理、算法入门和轻量实验场景。'
}

export async function getAdminTemplates(): Promise<AdminTemplateViewItem[]> {
  const raw = await httpGet<QuotaSpecResponse>('/v1/quota/spec/all')
  const specs = raw?.data || []

  return specs.map((item) => ({
    id: String(item.id),
    specId: item.id,
    name: normalizeSpecName(item),
    type: item.gpu > 0 ? 'GPU' : 'CPU',
    desc: buildSpecDesc(item),
    cpu: `${item.cpu} Core`,
    memory: `${item.memory} GiB`,
    gpu: `${item.gpu} 张`,
    storage: '平台默认挂载',
  }))
}

