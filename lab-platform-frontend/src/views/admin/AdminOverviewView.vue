<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getAdminOverview, type AdminOverviewSummary } from '@/api/admin'

const loading = ref(false)
const errorMessage = ref('')
const summary = ref<AdminOverviewSummary | null>(null)

async function loadOverview() {
  loading.value = true
  errorMessage.value = ''

  try {
    summary.value = await getAdminOverview()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '首页数据加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadOverview()
})
</script>

<template>
  <div class="page">
    <section class="hero-card">
      <h2>老师端首页</h2>
      <p>
        用于查看当前课程空间的用户情况、实验任务数量和实验环境运行状态。
      </p>
    </section>

    <section v-if="loading" class="state-card">
      正在加载首页数据...
    </section>

    <section v-else-if="errorMessage" class="state-card error">
      {{ errorMessage }}
    </section>

    <template v-else-if="summary">
      <section class="summary-grid">
        <div class="summary-card">
          <div class="label">当前项目组</div>
          <div class="value">{{ summary.currentOrgName || '-' }}</div>
        </div>

        <div class="summary-card">
          <div class="label">当前课程空间</div>
          <div class="value">{{ summary.currentSpaceName || '-' }}</div>
        </div>

        <div class="summary-card">
          <div class="label">教师人数</div>
          <div class="value">{{ summary.teacherCount }}</div>
        </div>

        <div class="summary-card">
          <div class="label">学生人数</div>
          <div class="value">{{ summary.studentCount }}</div>
        </div>

        <div class="summary-card">
          <div class="label">实验任务总数</div>
          <div class="value">{{ summary.experimentCount }}</div>
        </div>

        <div class="summary-card">
          <div class="label">运行中实验环境</div>
          <div class="value">{{ summary.runningEnvironmentCount }}</div>
        </div>
      </section>

      <section class="content-grid">
        <div class="panel">
          <div class="panel-title">老师端说明</div>
          <div class="notes">
            <p>1. 当前首页数据来自真实课程空间与实验环境接口。</p>
            <p>2. 后续可继续扩展模板管理、学生实验记录和资源监控。</p>
            <p>3. 当前教师端与管理员统一为管理后台入口。</p>
          </div>
        </div>

        <div class="panel">
          <div class="panel-title">当前课程概览</div>
          <div class="overview-box">
            <div class="overview-row">
              <span>课程空间</span>
              <strong>{{ summary.currentSpaceName || '-' }}</strong>
            </div>
            <div class="overview-row">
              <span>教师人数</span>
              <strong>{{ summary.teacherCount }}</strong>
            </div>
            <div class="overview-row">
              <span>学生人数</span>
              <strong>{{ summary.studentCount }}</strong>
            </div>
            <div class="overview-row">
              <span>运行中环境</span>
              <strong>{{ summary.runningEnvironmentCount }}</strong>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.hero-card,
.summary-card,
.panel,
.state-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 20px;
}

.hero-card h2 {
  margin: 0 0 10px;
  font-size: 24px;
}

.hero-card p {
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

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
}

.summary-card .label {
  color: #6b7280;
  font-size: 13px;
  margin-bottom: 8px;
}

.summary-card .value {
  font-size: 22px;
  font-weight: 700;
  color: #111827;
  line-height: 1.5;
  word-break: break-word;
}

.content-grid {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 16px;
}

.panel-title {
  margin-bottom: 16px;
  font-size: 18px;
  font-weight: 700;
  color: #111827;
}

.notes p {
  margin: 0 0 12px;
  color: #475569;
  line-height: 1.8;
}

.overview-box {
  background: #f8fafc;
  border-radius: 14px;
  padding: 16px;
}

.overview-row {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  padding: 10px 0;
  border-bottom: 1px dashed #dbe2ea;
  font-size: 14px;
}

.overview-row:last-child {
  border-bottom: none;
}

.overview-row span {
  color: #6b7280;
}

.overview-row strong {
  color: #111827;
}

@media (max-width: 1100px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
