import { httpDelete, httpGet, httpPatch, httpPost } from './request'
import { appConfig } from '@/config/app-config'
import { getSpaceId, getUsername } from '@/utils/storage'

export interface AlgorithmDevelopmentItem {
  id: string
  name: string
  description?: string
  framework_id?: string
  dataset_id?: string
  dataset_name?: string
  project_type?: string
  template_id?: string
  workbench_id?: string
  workbench_status?: string
  jupyter_url?: string
  created_at?: string
  updated_at?: string
}

export interface AlgorithmDevelopmentListResponse {
  total_count?: number
  current_page?: number
  total_page?: number
  data?: AlgorithmDevelopmentItem[]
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

export interface WorkbenchDetail {
  jupyter_url?: string
  dataset_id?: string
  container_code_path?: string
  container_dataset_path?: string
  workbench_msg?: string
  username?: string
  created_at?: string
  updated_at?: string
  workbench_status?: string
  framework_id?: string
  container_result_path?: string
  workbench_type?: string
  container_resource_json?: {
    cpu: number
    gpu: number
    memory: number
  }
  id: string
  project_id?: string
  space_id?: string
  user_id?: string
}

export interface StudentEnvironmentBootstrapResult {
  algorithmId: string
  algorithmName: string
  workbenchId?: string
}

export interface StudentExperimentRecordItem {
  algorithmId: string
  algorithmName: string
  workbenchId: string
  projectName: string
  templateName: string
  status: string
  statusLabel: string
  jupyterUrl: string
  createdAt: string
  updatedAt: string
  resourceText: string
}

function ensureStudentDefaults() {
  if (!appConfig.studentDefaultFrameworkId) {
    throw new Error('缺少 VITE_STUDENT_DEFAULT_FRAMEWORK_ID 配置')
  }

  if (!appConfig.studentDefaultDatasetId) {
    throw new Error('缺少 VITE_STUDENT_DEFAULT_DATASET_ID 配置')
  }

  if (!appConfig.studentDefaultDatasetName) {
    throw new Error('缺少 VITE_STUDENT_DEFAULT_DATASET_NAME 配置')
  }

  if (!appConfig.studentDefaultTemplateId) {
    throw new Error('缺少 VITE_STUDENT_DEFAULT_TEMPLATE_ID 配置')
  }
}

function normalizeEntityResponse<T>(raw: unknown): T {
  if (
    raw &&
    typeof raw === 'object' &&
    !Array.isArray(raw) &&
    'data' in raw
  ) {
    return (raw as { data: T }).data
  }

  return raw as T
}

function createRandomCode(length = 4) {
  return Math.random().toString(36).slice(2, 2 + length)
}

function safeName(name: string) {
  return name.replace(/[^a-zA-Z0-9-_]/g, '-')
}

function buildAlgorithmName() {
  const username = getUsername() || 'student'
  const prefix = appConfig.studentProjectNamePrefix || 'exp'
  const randomCode = createRandomCode(4)
  return `${prefix}-${safeName(username)}-${randomCode}`
}

function buildWorkbenchUrl(path?: string) {
  if (!path) return ''
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path
  }

  const base = appConfig.workbenchBaseUrl || ''
  return base ? `${base}${path}` : path
}

export function mapWorkbenchStatusToLabel(status?: string) {
  const normalized = (status || '').toUpperCase()

  if (normalized === 'RUNNING') return '运行中'
  if (normalized === 'STOP') return '已停止'
  if (normalized === 'WAITING') return '启动中'
  if (normalized === 'PENDING') return '启动中'
  if (normalized === 'CREATING') return '启动中'
  if (normalized === 'READY') return '启动中'
  if (normalized === 'FAILED') return '启动失败'
  if (normalized === 'CANCEL') return '已取消'

  return normalized || '未知状态'
}

function buildResourceText(resource?: { cpu: number; gpu: number; memory: number }) {
  if (!resource) return '-'
  return `${resource.cpu}C / ${resource.memory}G / ${resource.gpu}GPU`
}

export async function getQuotaSpecs() {
  const raw = await httpGet<QuotaSpecResponse>('/v1/quota/spec/all')
  return raw?.data || []
}

export async function getQuotaSpecById(specId: number | string) {
  const specs = await getQuotaSpecs()
  return specs.find((item) => String(item.id) === String(specId)) || null
}

export async function listAlgorithmDevelopments(spaceId: string) {
  return httpGet<AlgorithmDevelopmentListResponse>(
    `/v1/spaces/${spaceId}/algorithm_development`,
    {
      params: {
        limit: 100,
        page: 1,
        q: '',
      },
    },
  )
}

export async function createAlgorithmDevelopment(
  spaceId: string,
  payload: {
    projectName: string
  },
) {
  ensureStudentDefaults()

  const raw = await httpPost(
    `/v1/spaces/${spaceId}/algorithm_development`,
    {
      name: buildAlgorithmName(),
      description: '',
      framework_id: appConfig.studentDefaultFrameworkId,
      project_type: appConfig.studentDefaultProjectType,
      template_id: appConfig.studentDefaultTemplateId,
      dataset_id: appConfig.studentDefaultDatasetId,
      dataset_name: appConfig.studentDefaultDatasetName,
      upload_id: appConfig.studentDefaultUploadId || '',
    },
  )

  return normalizeEntityResponse<AlgorithmDevelopmentItem>(raw)
}

export async function getAlgorithmDevelopmentDetail(spaceId: string, algorithmId: string) {
  const raw = await httpGet(`/v1/spaces/${spaceId}/algorithm_development/${algorithmId}`)
  return normalizeEntityResponse<AlgorithmDevelopmentItem>(raw)
}

export async function createWorkbench(
  spaceId: string,
  algorithmId: string,
  payload: {
    cpu: number
    gpu: number
    memory: number
  },
) {
  const raw = await httpPost(
    `/v1/spaces/${spaceId}/algorithm_development/${algorithmId}/workbench`,
    {
      container_resource_json: {
        cpu: payload.cpu,
        gpu: payload.gpu,
        memory: payload.memory,
      },
    },
  )

  return normalizeEntityResponse<WorkbenchDetail>(raw)
}

export async function getWorkbenchDetail(
  spaceId: string,
  algorithmId: string,
  workbenchId: string,
) {
  const raw = await httpGet(
    `/v1/spaces/${spaceId}/algorithm_development/${algorithmId}/workbench/${workbenchId}`,
  )

  return normalizeEntityResponse<WorkbenchDetail>(raw)
}

export async function stopWorkbench(
  spaceId: string,
  algorithmId: string,
  workbenchId: string,
) {
  const raw = await httpPatch(
    `/v1/spaces/${spaceId}/algorithm_development/${algorithmId}/workbench/${workbenchId}`,
    {
      status: 'STOP',
    },
  )

  return normalizeEntityResponse<WorkbenchDetail>(raw)
}

export async function deleteWorkbench(
  spaceId: string,
  algorithmId: string,
  workbenchId: string,
) {
  return httpDelete(
    `/v1/spaces/${spaceId}/algorithm_development/${algorithmId}/workbench/${workbenchId}`,
  )
}

export async function ensureStudentAlgorithmAndWorkbench(payload: {
  spaceId: string
  projectName: string
  specId: number | string
}) {
  const spec = await getQuotaSpecById(payload.specId)

  if (!spec) {
    throw new Error(`未找到资源模板，specId=${payload.specId}`)
  }

  const createdAlgorithm = await createAlgorithmDevelopment(payload.spaceId, {
    projectName: payload.projectName,
  })

  const algorithmId = createdAlgorithm.id
  if (!algorithmId) {
    throw new Error('创建算法开发任务失败，未返回 algorithmId')
  }

  const workbench = await createWorkbench(payload.spaceId, algorithmId, {
    cpu: spec.cpu,
    gpu: spec.gpu,
    memory: spec.memory,
  })

  return {
    algorithmId,
    algorithmName: createdAlgorithm.name,
    workbenchId: workbench?.id,
  } as StudentEnvironmentBootstrapResult
}

export async function listStudentExperimentRecords() {
  const spaceId = getSpaceId()

  if (!spaceId) {
    throw new Error('缺少当前 spaceId')
  }

  const listResult = await listAlgorithmDevelopments(spaceId)
  const allItems = listResult?.data || []
  const username = getUsername() || ''
  const prefix = `${appConfig.studentProjectNamePrefix || 'exp'}-${safeName(username)}-`

  const myItems = allItems.filter((item) => {
    return (item.name || '').startsWith(prefix)
  })

  const records = await Promise.all(
    myItems.map(async (item) => {
      const detail = await getAlgorithmDevelopmentDetail(spaceId, item.id)

      let workbench: WorkbenchDetail | null = null
      if (detail.workbench_id) {
        try {
          workbench = await getWorkbenchDetail(spaceId, item.id, detail.workbench_id)
        } catch (error) {
          console.warn('获取 workbench 详情失败', error)
        }
      }

      const status = workbench?.workbench_status || detail.workbench_status || 'UNKNOWN'
      const jupyterUrl = buildWorkbenchUrl(workbench?.jupyter_url || detail.jupyter_url || '')
      const resourceText = buildResourceText(workbench?.container_resource_json)

      return {
        algorithmId: item.id,
        algorithmName: detail.name || item.name || '',
        workbenchId: workbench?.id || detail.workbench_id || '',
        projectName: detail.name || item.name || '',
        templateName: resourceText === '-' ? '实验资源模板' : resourceText,
        status,
        statusLabel: mapWorkbenchStatusToLabel(status),
        jupyterUrl,
        createdAt: workbench?.created_at || detail.created_at || '',
        updatedAt: workbench?.updated_at || detail.updated_at || '',
        resourceText,
      } as StudentExperimentRecordItem
    }),
  )

  return records.sort((a, b) => {
    return String(b.createdAt).localeCompare(String(a.createdAt))
  })
}

export function getCurrentSpaceIdForEnvironment() {
  return getSpaceId()
}

export function buildWorkbenchAccessUrl(path?: string) {
  return buildWorkbenchUrl(path)
}
