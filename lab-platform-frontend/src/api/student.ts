import { httpGet } from './request'
import { getOrgId, getSpaceId } from '@/utils/storage'

export interface StudentProjectItem {
  id: string
  name: string
  orgId: string
  orgName: string
  description: string
}

export interface QuotaSpecItem {
  id: number
  name: string
  desc: string
  cpu: number
  memory: number
  gpu: number
}

interface QuotaSpecResponse {
  data: QuotaSpecItem[]
}

export interface StudentTemplateItem {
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

interface SpaceChildItem {
  id: string
  short_name: string
}

interface OrganizationSpaceItem {
  id: string
  short_name: string
  spaces: SpaceChildItem[]
}

function buildProjectDescription(spaceName: string, orgName: string) {
  return `该实验项目来自「${orgName}」项目组下的课程空间「${spaceName}」，当前支持在线实验环境申请、资源模板选择与实验记录留存。`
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

export async function getStudentProjects(): Promise<StudentProjectItem[]> {
  const orgSpaces = await httpGet<OrganizationSpaceItem[]>('/v1/organizations/spaces')

  const projects: StudentProjectItem[] = []

  for (const org of orgSpaces) {
    for (const space of org.spaces || []) {
      projects.push({
        id: space.id,
        name: space.short_name,
        orgId: org.id,
        orgName: org.short_name,
        description: buildProjectDescription(space.short_name, org.short_name),
      })
    }
  }

  return projects
}

export async function getStudentResourceTemplates(): Promise<StudentTemplateItem[]> {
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

export function getDefaultSelectedProjectId(projects: StudentProjectItem[]) {
  const currentSpaceId = getSpaceId()
  if (currentSpaceId && projects.some((item) => item.id === currentSpaceId)) {
    return currentSpaceId
  }
  return projects[0]?.id || ''
}

export function getDefaultSelectedOrgId(projects: StudentProjectItem[]) {
  const currentOrgId = getOrgId()
  if (currentOrgId && projects.some((item) => item.orgId === currentOrgId)) {
    return currentOrgId
  }
  return projects[0]?.orgId || ''
}
