<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { getAdminUsers, type AdminUserItem } from '@/api/admin'

const loading = ref(false)
const errorMessage = ref('')
const keyword = ref('')
const selectedRole = ref<'all' | 'student' | 'teacher'>('all')

const users = ref<AdminUserItem[]>([])

const filteredUsers = computed(() => {
  return users.value.filter((item) => {
    const matchKeyword =
      !keyword.value ||
      item.username.toLowerCase().includes(keyword.value.toLowerCase()) ||
      item.realName.toLowerCase().includes(keyword.value.toLowerCase())

    const matchRole =
      selectedRole.value === 'all' || item.role === selectedRole.value

    return matchKeyword && matchRole
  })
})

async function loadUsers() {
  loading.value = true
  errorMessage.value = ''

  try {
    users.value = await getAdminUsers()
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '加载用户列表失败'
  } finally {
    loading.value = false
  }
}

function roleLabel(role: AdminUserItem['role']) {
  if (role === 'teacher') return '老师'
  if (role === 'student') return '学生'
  return '未知'
}

onMounted(() => {
  loadUsers()
})
</script>

<template>
  <div class="page">
    <section class="hero-card">
      <h2>用户管理</h2>
      <p>
        查看当前课程空间下的老师与学生账号。当前页面先聚焦展示和筛选，不做新增、编辑和停用操作。
      </p>
    </section>

    <section class="filter-card">
      <div class="filter-row">
        <input
          v-model="keyword"
          class="input"
          placeholder="搜索用户名"
        />

        <select v-model="selectedRole" class="select">
          <option value="all">全部角色</option>
          <option value="teacher">老师</option>
          <option value="student">学生</option>
        </select>
      </div>
    </section>

    <section v-if="loading" class="state-card">
      正在加载用户列表...
    </section>

    <section v-else-if="errorMessage" class="state-card error">
      {{ errorMessage }}
    </section>

    <section v-else class="table-panel">
      <div class="table-header">
        <div>用户名</div>
        <div>显示名称</div>
        <div>角色</div>
        <div>状态</div>
        <div>最近登录时间</div>
      </div>

      <div v-for="item in filteredUsers" :key="item.id" class="table-row">
        <div class="user-name">{{ item.username }}</div>
        <div>{{ item.realName }}</div>

        <div>
          <span
            class="role-tag"
            :class="{
              teacher: item.role === 'teacher',
              student: item.role === 'student',
              unknown: item.role === 'unknown',
            }"
          >
            {{ roleLabel(item.role) }}
          </span>
        </div>

        <div>
          <span class="status-tag">{{ item.status }}</span>
        </div>

        <div>{{ item.lastLoginTime }}</div>
      </div>

      <div v-if="!filteredUsers.length" class="empty-box">
        当前没有匹配的用户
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
  grid-template-columns: 1.2fr 1.2fr 0.8fr 0.8fr 1fr;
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

.user-name {
  font-weight: 700;
  color: #111827;
}

.role-tag,
.status-tag {
  display: inline-block;
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.role-tag.teacher {
  background: #eff6ff;
  color: #1d4ed8;
}

.role-tag.student {
  background: #ecfeff;
  color: #0f766e;
}

.role-tag.unknown {
  background: #f3f4f6;
  color: #6b7280;
}

.status-tag {
  background: #dcfce7;
  color: #166534;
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
