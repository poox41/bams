<script setup lang="ts">
import { computed, ref } from 'vue'

type AuditType = '登录' | '环境创建' | '模板修改' | '用户管理'
type AuditResult = '成功' | '失败'

interface AuditItem {
  id: string
  operator: string
  type: AuditType
  module: string
  content: string
  result: AuditResult
  time: string
}

const keyword = ref('')
const selectedType = ref<'all' | AuditType>('all')

const logs = ref<AuditItem[]>([
  {
    id: 'log-001',
    operator: 'student01',
    type: '登录',
    module: '认证中心',
    content: '用户登录系统',
    result: '成功',
    time: '2026-04-14 14:20:10',
  },
  {
    id: 'log-002',
    operator: 'teacher01',
    type: '模板修改',
    module: '模板管理',
    content: '修改 GPU 标准环境模板镜像',
    result: '成功',
    time: '2026-04-14 13:10:25',
  },
  {
    id: 'log-003',
    operator: 'student08',
    type: '环境创建',
    module: '实验环境',
    content: '启动目标检测入门实验环境',
    result: '成功',
    time: '2026-04-14 15:02:12',
  },
  {
    id: 'log-004',
    operator: 'admin01',
    type: '用户管理',
    module: '用户管理',
    content: '停用 student08 账号',
    result: '成功',
    time: '2026-04-12 16:40:03',
  },
])

const filteredLogs = computed(() => {
  return logs.value.filter((item) => {
    const matchKeyword =
      !keyword.value ||
      item.operator.includes(keyword.value) ||
      item.module.includes(keyword.value) ||
      item.content.includes(keyword.value)

    const matchType =
      selectedType.value === 'all' || item.type === selectedType.value

    return matchKeyword && matchType
  })
})
</script>

<template>
  <div class="page">
    <section class="hero-card">
      <h2>审计日志</h2>
      <p>记录平台关键操作，包括登录、环境创建、模板修改和用户管理等行为。</p>
    </section>

    <section class="filter-card">
      <div class="filter-row">
        <input
          v-model="keyword"
          class="input"
          placeholder="搜索操作人 / 模块 / 内容"
        />
        <select v-model="selectedType" class="select">
          <option value="all">全部类型</option>
          <option value="登录">登录</option>
          <option value="环境创建">环境创建</option>
          <option value="模板修改">模板修改</option>
          <option value="用户管理">用户管理</option>
        </select>
      </div>
    </section>

    <section class="table-card">
      <div class="table-header">
        <div>操作人</div>
        <div>操作类型</div>
        <div>模块</div>
        <div>操作内容</div>
        <div>结果</div>
        <div>时间</div>
      </div>

      <div v-for="item in filteredLogs" :key="item.id" class="table-row">
        <div class="operator">{{ item.operator }}</div>
        <div>
          <span class="type-tag">{{ item.type }}</span>
        </div>
        <div>{{ item.module }}</div>
        <div>{{ item.content }}</div>
        <div>
          <span class="result-tag" :class="item.result === '成功' ? 'ok' : 'fail'">
            {{ item.result }}
          </span>
        </div>
        <div>{{ item.time }}</div>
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
.filter-card,
.table-card {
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

.filter-row {
  display: grid;
  grid-template-columns: 1fr 180px;
  gap: 14px;
}

.input,
.select {
  width: 100%;
  border: 1px solid #d1d5db;
  border-radius: 12px;
  padding: 12px 14px;
  font-size: 14px;
  background: #fff;
}

.table-header,
.table-row {
  display: grid;
  grid-template-columns: 0.9fr 0.9fr 1fr 1.8fr 0.8fr 1.2fr;
  gap: 12px;
  align-items: center;
}

.table-header {
  padding-bottom: 12px;
  border-bottom: 1px solid #e5e7eb;
  color: #6b7280;
  font-size: 13px;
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

.operator {
  font-weight: 700;
}

.type-tag,
.result-tag {
  display: inline-block;
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.type-tag {
  background: #eff6ff;
  color: #1d4ed8;
}

.result-tag.ok {
  background: #dcfce7;
  color: #166534;
}

.result-tag.fail {
  background: #fee2e2;
  color: #b91c1c;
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

  .filter-row {
    grid-template-columns: 1fr;
  }
}
</style>
