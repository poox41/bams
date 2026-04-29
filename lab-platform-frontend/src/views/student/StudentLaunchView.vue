<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  buildWorkbenchAccessUrl,
  ensureStudentAlgorithmAndWorkbench,
  getAlgorithmDevelopmentDetail,
  getCurrentSpaceIdForEnvironment,
  getWorkbenchDetail,
} from '@/api/environment'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const errorMessage = ref('')
const canEnter = ref(false)

const algorithmId = ref('')
const algorithmName = ref('')
const workbenchId = ref('')
const jupyterUrl = ref('')
const currentStatus = ref('准备中')

let timer: number | null = null

const projectName = computed(() => String(route.query.projectName || '实验项目'))
const orgName = computed(() => String(route.query.orgName || ''))
const templateName = computed(() => String(route.query.templateName || '资源模板'))
const specId = computed(() => String(route.query.specId || ''))

const spaceId = computed(() => {
  return String(route.params.id || getCurrentSpaceIdForEnvironment() || '')
})

const steps = computed(() => [
  {
    title: '已提交实验环境申请',
    desc: '系统已接收实验项目与资源模板请求。',
    done: ['创建实验任务中', '配置工作台中', '环境启动中', '实验环境已就绪'].includes(currentStatus.value),
  },
  {
    title: '正在创建实验任务',
    desc: '系统正在自动创建实验任务并绑定基础配置。',
    done: ['配置工作台中', '环境启动中', '实验环境已就绪'].includes(currentStatus.value),
  },
  {
    title: '正在配置实验工作台',
    desc: '系统正在申请资源并启动实验工作台容器。',
    done: ['环境启动中', '实验环境已就绪'].includes(currentStatus.value),
  },
  {
    title: '实验环境已就绪',
    desc: '你现在可以进入在线实验工作台。',
    done: currentStatus.value === '实验环境已就绪',
  },
])

function stopPolling() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

async function pollEnvironmentStatus() {
  if (!spaceId.value || !algorithmId.value) return

  try {
    const algorithm = await getAlgorithmDevelopmentDetail(spaceId.value, algorithmId.value)

    if (algorithm.workbench_id) {
      workbenchId.value = algorithm.workbench_id
    }

    if (!workbenchId.value) {
      currentStatus.value = '配置工作台中'
      return
    }

    const workbench = await getWorkbenchDetail(
      spaceId.value,
      algorithmId.value,
      workbenchId.value,
    )

    const status = (workbench.workbench_status || algorithm.workbench_status || '').toUpperCase()

    if (status === 'RUNNING') {
      currentStatus.value = '实验环境已就绪'
      canEnter.value = true
      jupyterUrl.value = buildWorkbenchAccessUrl(
        workbench.jupyter_url || algorithm.jupyter_url || '',
      )
      stopPolling()
      return
    }

    if (status === 'STOP') {
      currentStatus.value = '实验已停止'
      stopPolling()
      return
    }

    if (status === 'FAILED' || status === 'CANCEL') {
      currentStatus.value = '实验启动失败'
      errorMessage.value = `实验环境启动失败，当前状态：${status}`
      stopPolling()
      return
    }

    if (
      status === 'WAITING' ||
      status === 'PENDING' ||
      status === 'CREATING' ||
      status === 'READY'
    ) {
      currentStatus.value = '环境启动中'
      return
    }

    currentStatus.value = status || '环境启动中'
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '轮询实验环境状态失败'
    stopPolling()
  }
}

function startPolling() {
  stopPolling()
  timer = window.setInterval(() => {
    pollEnvironmentStatus()
  }, 3000)
}

async function bootstrapEnvironment() {
  loading.value = true
  errorMessage.value = ''
  currentStatus.value = '创建实验任务中'

  try {
    if (!spaceId.value) {
      throw new Error('缺少当前实验 spaceId')
    }

    if (!specId.value) {
      throw new Error('缺少资源模板 specId')
    }

    const result = await ensureStudentAlgorithmAndWorkbench({
      spaceId: spaceId.value,
      projectName: projectName.value,
      specId: specId.value,
    })

    algorithmId.value = result.algorithmId
    algorithmName.value = result.algorithmName
    workbenchId.value = result.workbenchId || ''

    currentStatus.value = '环境启动中'
    await pollEnvironmentStatus()
    startPolling()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '启动实验环境失败'
  } finally {
    loading.value = false
  }
}

function enterWorkspace() {
  if (!jupyterUrl.value) return
  window.open(jupyterUrl.value, '_blank')
}

function goRecords() {
  router.push('/student/records')
}

onMounted(() => {
  bootstrapEnvironment()
})

onBeforeUnmount(() => {
  stopPolling()
})
</script>

<template>
  <div class="page">
    <section class="banner">
      <h2>实验环境启动中</h2>
      <p>
        平台正在为你准备实验环境。系统会自动创建实验任务、分配资源并启动在线实验工作台。
      </p>
    </section>

    <section class="grid">
      <div class="panel">
        <div class="panel-title">启动进度</div>

        <div class="step-list">
          <div v-for="(step, index) in steps" :key="step.title" class="step-item">
            <div class="step-dot" :class="{ active: step.done }">
              {{ step.done ? '✓' : index + 1 }}
            </div>
            <div class="step-content">
              <div class="step-title">{{ step.title }}</div>
              <div class="step-desc">{{ step.desc }}</div>
            </div>
          </div>
        </div>
      </div>

      <div class="panel">
        <div class="panel-title">当前启动信息</div>

        <div class="info-card">
          <div class="info-row">
            <span>实验项目</span>
            <strong>{{ projectName }}</strong>
          </div>
          <div class="info-row">
            <span>所属项目组</span>
            <strong>{{ orgName || '-' }}</strong>
          </div>
          <div class="info-row">
            <span>资源模板</span>
            <strong>{{ templateName }}</strong>
          </div>
          <div class="info-row">
            <span>当前状态</span>
            <strong>{{ currentStatus }}</strong>
          </div>
          <div v-if="algorithmId" class="info-row">
            <span>实验任务 ID</span>
            <strong>{{ algorithmId }}</strong>
          </div>
          <div v-if="algorithmName" class="info-row">
            <span>实验任务名称</span>
            <strong>{{ algorithmName }}</strong>
          </div>
        </div>

        <div v-if="loading" class="loading-tip">
          正在启动实验环境，请稍候...
        </div>

        <div v-if="errorMessage" class="error-tip">
          {{ errorMessage }}
        </div>

        <div class="actions">
          <button class="primary-btn" :disabled="!canEnter" @click="enterWorkspace">
            {{ canEnter ? '进入实验工作台' : '环境启动中...' }}
          </button>
          <button class="ghost-btn" @click="goRecords">查看实验记录</button>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.banner,
.panel {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 20px;
}

.banner h2,
.panel-title {
  margin: 0 0 10px;
  font-size: 22px;
  font-weight: 700;
}

.banner p {
  margin: 0;
  color: #6b7280;
  line-height: 1.8;
}

.grid {
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 16px;
}

.step-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.step-item {
  display: flex;
  gap: 14px;
  align-items: flex-start;
}

.step-dot {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #e5e7eb;
  color: #6b7280;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  flex: none;
}

.step-dot.active {
  background: #2563eb;
  color: #fff;
}

.step-title {
  font-size: 15px;
  font-weight: 700;
  color: #111827;
}

.step-desc {
  margin-top: 6px;
  color: #6b7280;
  font-size: 13px;
  line-height: 1.7;
}

.info-card {
  background: #f8fafc;
  border-radius: 14px;
  padding: 16px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  padding: 10px 0;
  border-bottom: 1px dashed #dbe2ea;
  font-size: 14px;
}

.info-row:last-child {
  border-bottom: none;
}

.info-row span {
  color: #6b7280;
}

.info-row strong {
  color: #111827;
  word-break: break-all;
}

.loading-tip {
  margin-top: 14px;
  color: #475569;
  font-size: 13px;
}

.error-tip {
  margin-top: 14px;
  padding: 12px 14px;
  border-radius: 12px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #b91c1c;
  font-size: 13px;
  line-height: 1.7;
}

.actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 18px;
}

.primary-btn,
.ghost-btn {
  border: none;
  border-radius: 12px;
  padding: 13px 16px;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
}

.primary-btn {
  background: #2563eb;
  color: #fff;
}

.primary-btn:disabled {
  background: #93c5fd;
  cursor: not-allowed;
}

.ghost-btn {
  background: #eef2ff;
  color: #3730a3;
}

@media (max-width: 1100px) {
  .grid {
    grid-template-columns: 1fr;
  }
}
</style>
