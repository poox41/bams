<script setup lang="ts">
const summaryCards = [
  { label: 'GPU 总量', value: '8' },
  { label: '已使用 GPU', value: '5' },
  { label: '可用 GPU', value: '3' },
  { label: '节点总数', value: '8' },
]

const gpuUsage = [
  { name: 'node-01', gpu: '72%', cpu: '55%', memory: '61%', status: '正常' },
  { name: 'node-02', gpu: '49%', cpu: '43%', memory: '58%', status: '正常' },
  { name: 'node-03', gpu: '91%', cpu: '81%', memory: '77%', status: '关注' },
  { name: 'node-04', gpu: '36%', cpu: '39%', memory: '45%', status: '正常' },
]

function barWidth(value: string) {
  return { width: value }
}
</script>

<template>
  <div class="page">
    <section class="hero-card">
      <h2>GPU / 节点监控</h2>
      <p>查看底层资源使用情况，包括 GPU 利用率、节点 CPU/内存负载和异常状态提示。</p>
    </section>

    <section class="summary-grid">
      <div v-for="item in summaryCards" :key="item.label" class="summary-card">
        <div class="label">{{ item.label }}</div>
        <div class="value">{{ item.value }}</div>
      </div>
    </section>

    <section class="panel">
      <div class="panel-title">节点资源使用情况</div>

      <div class="monitor-list">
        <div v-for="item in gpuUsage" :key="item.name" class="monitor-card">
          <div class="card-top">
            <div class="node-name">{{ item.name }}</div>
            <span class="status-tag" :class="item.status === '正常' ? 'ok' : 'warn'">
              {{ item.status }}
            </span>
          </div>

          <div class="metric">
            <div class="metric-header">
              <span>GPU</span>
              <strong>{{ item.gpu }}</strong>
            </div>
            <div class="progress">
              <div class="progress-inner gpu" :style="barWidth(item.gpu)" />
            </div>
          </div>

          <div class="metric">
            <div class="metric-header">
              <span>CPU</span>
              <strong>{{ item.cpu }}</strong>
            </div>
            <div class="progress">
              <div class="progress-inner cpu" :style="barWidth(item.cpu)" />
            </div>
          </div>

          <div class="metric">
            <div class="metric-header">
              <span>内存</span>
              <strong>{{ item.memory }}</strong>
            </div>
            <div class="progress">
              <div class="progress-inner memory" :style="barWidth(item.memory)" />
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="panel">
      <div class="panel-title">监控说明</div>
      <div class="notes">
        <p>1. 当前数据为前端模拟数据，后续接入真实监控接口。</p>
        <p>2. 节点状态为“关注”时，表示该节点资源负载偏高。</p>
        <p>3. 后续可增加 GPU 趋势图、节点详情页和异常告警弹窗。</p>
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

.hero-card,
.summary-card,
.panel {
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

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.summary-card .label {
  color: #6b7280;
  font-size: 13px;
  margin-bottom: 8px;
}

.summary-card .value {
  font-size: 24px;
  font-weight: 700;
  color: #111827;
}

.panel-title {
  margin-bottom: 16px;
  font-size: 18px;
  font-weight: 700;
}

.monitor-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.monitor-card {
  background: #f8fafc;
  border: 1px solid #eef2f7;
  border-radius: 16px;
  padding: 16px;
}

.card-top {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
  margin-bottom: 14px;
}

.node-name {
  font-size: 16px;
  font-weight: 700;
  color: #111827;
}

.status-tag {
  display: inline-block;
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.status-tag.ok {
  background: #dcfce7;
  color: #166534;
}

.status-tag.warn {
  background: #fef3c7;
  color: #92400e;
}

.metric {
  margin-bottom: 14px;
}

.metric:last-child {
  margin-bottom: 0;
}

.metric-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  color: #475569;
  font-size: 14px;
}

.progress {
  height: 10px;
  border-radius: 999px;
  background: #e5e7eb;
  overflow: hidden;
}

.progress-inner {
  height: 100%;
  border-radius: 999px;
}

.progress-inner.gpu {
  background: #2563eb;
}

.progress-inner.cpu {
  background: #10b981;
}

.progress-inner.memory {
  background: #8b5cf6;
}

.notes p {
  margin: 0 0 12px;
  color: #475569;
  line-height: 1.8;
}

@media (max-width: 1100px) {
  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .monitor-list {
    grid-template-columns: 1fr;
  }
}
</style>
