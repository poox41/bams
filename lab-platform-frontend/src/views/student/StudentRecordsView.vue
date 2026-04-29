<script setup lang="ts">
import { onMounted, ref } from 'vue'
import {
  deleteWorkbench,
  listStudentExperimentRecords,
  stopWorkbench,
  type StudentExperimentRecordItem,
} from '@/api/environment'
import { getSpaceId } from '@/utils/storage'

const loading = ref(false)
const actionLoading = ref(false)
const errorMessage = ref('')
const records = ref<StudentExperimentRecordItem[]>([])

async function loadRecords() {
  loading.value = true
  errorMessage.value = ''

  try {
    records.value = await listStudentExperimentRecords()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '加载实验记录失败'
  } finally {
    loading.value = false
  }
}

function enterWorkspace(item: StudentExperimentRecordItem) {
  if (!item.jupyterUrl) return
  window.open(item.jupyterUrl, '_blank')
}

async function handleStop(item: StudentExperimentRecordItem) {
  const spaceId = getSpaceId()
  if (!spaceId || !item.algorithmId || !item.workbenchId) return

  actionLoading.value = true
  try {
    await stopWorkbench(spaceId, item.algorithmId, item.workbenchId)
    await loadRecords()
  } catch (error) {
    alert(error instanceof Error ? error.message : '停止实验失败')
  } finally {
    actionLoading.value = false
  }
}

async function handleRelease(item: StudentExperimentRecordItem) {
  const spaceId = getSpaceId()
  if (!spaceId || !item.algorithmId || !item.workbenchId) return

  const ok = window.confirm(`确认释放实验环境「${item.projectName}」吗？`)
  if (!ok) return

  actionLoading.value = true
  try {
    await deleteWorkbench(spaceId, item.algorithmId, item.workbenchId)
    await loadRecords()
  } catch (error) {
    alert(error instanceof Error ? error.message : '释放实验失败')
  } finally {
    actionLoading.value = false
  }
}

onMounted(() => {
  loadRecords()
})
</script>

<template>
  <div class="page">
    <section class="banner">
      <h2>我的实验记录</h2>
      <p>
        这里展示你最近启动过的实验环境。你可以再次进入实验工作台，也可以停止或释放实验环境。
      </p>
    </section>

    <section v-if="loading" class="state-card">
      正在加载实验记录...
    </section>

    <section v-else-if="errorMessage" class="state-card error">
      {{ errorMessage }}
    </section>

    <section v-else class="table-panel">
      <div class="table-header">
        <div>实验任务名称</div>
        <div>资源模板</div>
        <div>状态</div>
        <div>创建时间</div>
        <div>最近更新时间</div>
        <div>操作</div>
      </div>

      <div v-for="item in records" :key="item.algorithmId" class="table-row">
        <div>
          <div class="record-name">{{ item.projectName }}</div>
          <div class="record-sub">任务ID：{{ item.algorithmId }}</div>
        </div>

        <div>{{ item.resourceText }}</div>

        <div>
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

        <div>{{ item.createdAt || '-' }}</div>
        <div>{{ item.updatedAt || '-' }}</div>

        <div class="actions">
          <button
            class="text-btn"
            :disabled="!item.jupyterUrl || actionLoading"
            @click="enterWorkspace(item)"
          >
            进入工作台
          </button>

          <button
            class="text-btn"
            :disabled="item.status === 'STOP' || actionLoading"
            @click="handleStop(item)"
          >
            停止实验
          </button>

          <button
            class="text-btn danger"
            :disabled="actionLoading"
            @click="handleRelease(item)"
          >
            释放实验
          </button>
        </div>
      </div>

      <div v-if="!records.length" class="empty-box">
        暂无实验记录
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
.table-panel,
.state-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 20px;
}

.banner h2 {
  margin: 0 0 10px;
  font-size: 24px;
}

.banner p {
  margin: 0;
  color: #6b7280;
  line-height: 1.8;
}

.state-card {
  color: #475569;
}

.state-card.error {
  color: #b91c1c;
  background: #fef2f2;
  border-color: #fecaca;
}

.table-header,
.table-row {
  display: grid;
  grid-template-columns: 1.6fr 1fr 0.8fr 1fr 1fr 1.2fr;
  gap: 12px;
  align-items: center;
}

.table-header {
  font-size: 13px;
  color: #6b7280;
  padding-bottom: 12px;
  border-bottom: 1px solid #e5e7eb;
}

.table-row {
  padding: 16px 0;
  border-bottom: 1px solid #f1f5f9;
  font-size: 14px;
  color: #111827;
}

.table-row:last-child {
  border-bottom: none;
}

.record-name {
  font-weight: 700;
  color: #111827;
}

.record-sub {
  margin-top: 6px;
  font-size: 12px;
  color: #6b7280;
  word-break: break-all;
}

.status {
  display: inline-block;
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

.actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.text-btn {
  border: none;
  background: transparent;
  color: #2563eb;
  cursor: pointer;
  padding: 0;
}

.text-btn:disabled {
  color: #94a3b8;
  cursor: not-allowed;
}

.text-btn.danger {
  color: #dc2626;
}

.empty-box {
  padding: 20px 0 0;
  color: #6b7280;
  text-align: center;
}

@media (max-width: 1280px) {
  .table-header {
    display: none;
  }

  .table-row {
    grid-template-columns: 1fr;
    background: #f8fafc;
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 12px;
  }
}
</style>
