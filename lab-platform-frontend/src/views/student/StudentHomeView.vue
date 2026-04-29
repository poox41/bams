<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { listStudentExperimentRecords, type StudentExperimentRecordItem } from '@/api/environment'
import { getRoleName, getUsername } from '@/utils/storage'

const router = useRouter()

const loading = ref(false)
const errorMessage = ref('')
const records = ref<StudentExperimentRecordItem[]>([])

const username = computed(() => getUsername() || 'student')
const currentRoleName = computed(() => getRoleName() || 'student')

const runningRecords = computed(() =>
  records.value.filter((item) => item.status === 'RUNNING'),
)

const latestRecord = computed(() => {
  return records.value[0] || null
})

const weeklyExperimentCount = computed(() => {
  const now = Date.now()
  const sevenDaysAgo = now - 7 * 24 * 60 * 60 * 1000

  return records.value.filter((item) => {
    const ts = Number(item.createdAt)
    if (!Number.isFinite(ts) || ts <= 0) return false
    const ms = ts > 1e12 ? ts : ts * 1000
    return ms >= sevenDaysAgo
  }).length
})

const latestStatus = computed(() => {
  return latestRecord.value?.statusLabel || '-'
})

const latestUpdatedTime = computed(() => {
  return latestRecord.value?.updatedAt || '-'
})

const recentRecords = computed(() => {
  return records.value.slice(0, 2)
})

async function loadHomeData() {
  loading.value = true
  errorMessage.value = ''

  try {
    records.value = await listStudentExperimentRecords()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '首页数据加载失败'
  } finally {
    loading.value = false
  }
}

function goProjects() {
  router.push('/student/projects')
}

function goRecords() {
  router.push('/student/records')
}

function enterLatestWorkspace() {
  if (!latestRecord.value?.jupyterUrl) return
  window.open(latestRecord.value.jupyterUrl, '_blank')
}

onMounted(() => {
  loadHomeData()
})
</script>

<template>
  <div class="page">
    <section class="hero">
      <div>
        <h2>欢迎回来，{{ username }}</h2>
        <p>
          当前登录角色为「{{ currentRoleName }}」。
          你可以快速进入实验项目、启动实验环境，并查看自己的实验记录。
        </p>
      </div>

      <div class="hero-actions">
        <button class="primary-btn" @click="goProjects">进入实验项目</button>
        <button class="ghost-btn" @click="goRecords">查看实验记录</button>
        <button
          class="ghost-btn"
          :disabled="!latestRecord?.jupyterUrl"
          @click="enterLatestWorkspace"
        >
          再次进入最近实验
        </button>
      </div>
    </section>

    <section class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">当前角色</div>
        <div class="stat-value">{{ currentRoleName }}</div>
      </div>

      <div class="stat-card">
        <div class="stat-label">本周实验数</div>
        <div class="stat-value">{{ weeklyExperimentCount }}</div>
      </div>

      <div class="stat-card">
        <div class="stat-label">运行中实验</div>
        <div class="stat-value">{{ runningRecords.length }}</div>
      </div>

      <div class="stat-card">
        <div class="stat-label">最近实验状态</div>
        <div class="stat-value">{{ latestStatus }}</div>
      </div>
    </section>

    <section v-if="loading" class="state-card">
      正在加载首页数据...
    </section>

    <section v-else-if="errorMessage" class="state-card error">
      {{ errorMessage }}
    </section>

    <section v-else class="content-grid">
      <div class="panel">
        <div class="panel-header">
          <h3>最近实验</h3>
          <button class="text-btn" @click="goRecords">查看全部</button>
        </div>

        <div v-if="recentRecords.length" class="experiment-list">
          <div
            v-for="item in recentRecords"
            :key="item.algorithmId"
            class="experiment-card"
          >
            <div class="experiment-top">
              <div>
                <div class="experiment-name">{{ item.projectName }}</div>
                <div class="experiment-course">任务ID：{{ item.algorithmId }}</div>
              </div>

              <span
                class="status"
                :class="{
                  running: item.status === 'RUNNING',
                  waiting:
                    item.status === 'WAITING' ||
                    item.status === 'PENDING' ||
                    item.status === 'CREATING' ||
                    item.status === 'READY',
                  stopped: item.status === 'STOP',
                  failed: item.status === 'FAILED' || item.status === 'CANCEL',
                }"
              >
                {{ item.statusLabel }}
              </span>
            </div>

            <div class="experiment-meta">
              <div>资源信息：{{ item.resourceText || '-' }}</div>
              <div>最近更新时间：{{ item.updatedAt || '-' }}</div>
            </div>
          </div>
        </div>

        <div v-else class="empty-box">
          暂无实验记录，去“实验项目”页启动你的第一个实验吧。
        </div>
      </div>

      <div class="panel">
        <div class="panel-header">
          <h3>平台说明</h3>
        </div>

        <div class="notes">
          <p>1. 先选择实验项目，再选择资源模板。</p>
          <p>2. 平台会自动创建实验任务并分配实验环境。</p>
          <p>3. 环境启动完成后，可直接进入 JupyterLab 实验工作台。</p>
          <p>4. 在“我的实验记录”中可以查看、停止或释放实验环境。</p>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.hero {
  background: linear-gradient(135deg, #1d4ed8, #2563eb);
  color: #fff;
  border-radius: 20px;
  padding: 24px;
  display: flex;
  justify-content: space-between;
  gap: 20px;
  align-items: center;
}

.hero h2 {
  margin: 0 0 10px;
  font-size: 28px;
}

.hero p {
  margin: 0;
  line-height: 1.8;
  opacity: 0.95;
  max-width: 760px;
}

.hero-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.primary-btn,
.ghost-btn,
.text-btn {
  border: none;
  cursor: pointer;
  border-radius: 10px;
  font-size: 14px;
}

.primary-btn {
  background: #fff;
  color: #1d4ed8;
  padding: 12px 16px;
  font-weight: 700;
}

.ghost-btn {
  background: rgba(255, 255, 255, 0.16);
  color: #fff;
  padding: 12px 16px;
}

.ghost-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.text-btn {
  background: transparent;
  color: #2563eb;
  padding: 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
}

.stat-card,
.panel,
.state-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 18px;
}

.stat-label {
  color: #6b7280;
  font-size: 13px;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  color: #111827;
  line-height: 1.5;
  word-break: break-word;
}

.state-card {
  color: #475569;
}

.state-card.error {
  color: #b91c1c;
  background: #fef2f2;
  border-color: #fecaca;
}

.content-grid {
  display: grid;
  grid-template-columns: 1.6fr 1fr;
  gap: 16px;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.panel-header h3 {
  margin: 0;
  font-size: 18px;
}

.experiment-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.experiment-card {
  border: 1px solid #eef2f7;
  border-radius: 14px;
  padding: 16px;
  background: #f8fafc;
}

.experiment-top {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.experiment-name {
  font-size: 16px;
  font-weight: 700;
  color: #111827;
}

.experiment-course {
  font-size: 13px;
  color: #6b7280;
  margin-top: 6px;
  word-break: break-all;
}

.experiment-meta {
  margin-top: 10px;
  font-size: 13px;
  color: #475569;
  line-height: 1.8;
}

.status {
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.status.running {
  background: #dbeafe;
  color: #1d4ed8;
}

.status.waiting {
  background: #fef3c7;
  color: #92400e;
}

.status.stopped {
  background: #f3f4f6;
  color: #6b7280;
}

.status.failed {
  background: #fee2e2;
  color: #b91c1c;
}

.notes p {
  margin: 0 0 12px;
  color: #475569;
  line-height: 1.8;
}

.empty-box {
  padding: 16px 0;
  color: #6b7280;
}

@media (max-width: 1100px) {
  .content-grid {
    grid-template-columns: 1fr;
  }

  .hero {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
