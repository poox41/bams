<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { getAdminTemplates, type AdminTemplateViewItem } from '@/api/admin'

const loading = ref(false)
const errorMessage = ref('')
const keyword = ref('')
const selectedType = ref<'all' | 'CPU' | 'GPU'>('all')

const templates = ref<AdminTemplateViewItem[]>([])

const filteredTemplates = computed(() => {
  return templates.value.filter((item) => {
    const matchKeyword =
      !keyword.value ||
      item.name.toLowerCase().includes(keyword.value.toLowerCase()) ||
      item.desc.toLowerCase().includes(keyword.value.toLowerCase())

    const matchType =
      selectedType.value === 'all' || item.type === selectedType.value

    return matchKeyword && matchType
  })
})

async function loadTemplates() {
  loading.value = true
  errorMessage.value = ''

  try {
    templates.value = await getAdminTemplates()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '加载资源模板失败'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadTemplates()
})
</script>

<template>
  <div class="page">
    <section class="hero-card">
      <h2>资源模板列表</h2>
      <p>
        查看当前平台可供学生实验使用的资源模板，包括 CPU、内存和 GPU 规格。
      </p>
    </section>

    <section class="filter-card">
      <div class="filter-row">
        <input
          v-model="keyword"
          class="input"
          placeholder="搜索模板名称或说明"
        />

        <select v-model="selectedType" class="select">
          <option value="all">全部类型</option>
          <option value="CPU">CPU</option>
          <option value="GPU">GPU</option>
        </select>
      </div>
    </section>

    <section v-if="loading" class="state-card">
      正在加载资源模板...
    </section>

    <section v-else-if="errorMessage" class="state-card error">
      {{ errorMessage }}
    </section>

    <section v-else class="table-panel">
      <div class="table-header">
        <div>模板名称</div>
        <div>类型</div>
        <div>CPU</div>
        <div>内存</div>
        <div>GPU</div>
        <div>存储</div>
        <div>说明</div>
      </div>

      <div v-for="item in filteredTemplates" :key="item.id" class="table-row">
        <div class="template-name">{{ item.name }}</div>

        <div>
          <span
            class="type-tag"
            :class="item.type === 'GPU' ? 'gpu' : 'cpu'"
          >
            {{ item.type }}
          </span>
        </div>

        <div>{{ item.cpu }}</div>
        <div>{{ item.memory }}</div>
        <div>{{ item.gpu }}</div>
        <div>{{ item.storage }}</div>
        <div class="template-desc">{{ item.desc }}</div>
      </div>

      <div v-if="!filteredTemplates.length" class="empty-box">
        当前没有匹配的资源模板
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
.table-panel,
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
  outline: none;
}

.input:focus,
.select:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.1);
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
  grid-template-columns: 1.2fr 0.8fr 0.8fr 0.8fr 0.8fr 1fr 1.8fr;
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

.template-name {
  font-weight: 700;
  color: #111827;
}

.template-desc {
  color: #475569;
  line-height: 1.8;
}

.type-tag {
  display: inline-block;
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.type-tag.cpu {
  background: #ecfeff;
  color: #0f766e;
}

.type-tag.gpu {
  background: #eff6ff;
  color: #1d4ed8;
}

.empty-box {
  padding: 20px 0 0;
  color: #6b7280;
  text-align: center;
}

@media (max-width: 1100px) {
  .filter-row {
    grid-template-columns: 1fr;
  }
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
