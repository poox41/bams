<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { studentMenus } from '@/constants/menu'
import { clearAuthStorage, getUsername } from '@/utils/storage'

const route = useRoute()
const router = useRouter()

const pageTitle = computed(() => {
  return (route.meta.title as string) || '学生端'
})

const currentUserName = computed(() => {
  return getUsername() || 'student'
})

function isActive(path?: string) {
  return !!path && route.path.startsWith(path)
}

function logout() {
  clearAuthStorage()
  router.push('/login')
}
</script>

<template>
  <div class="layout">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-title">实验教学平台</div>
        <div class="brand-subtitle">学生端</div>
      </div>

      <nav class="menu">
        <RouterLink
          v-for="item in studentMenus"
          :key="item.key"
          :to="item.path || '/student/home'"
          class="menu-item"
          :class="{ active: isActive(item.path) }"
        >
          {{ item.title }}
        </RouterLink>
      </nav>
    </aside>

    <div class="main">
      <header class="header">
        <div>
          <h1 class="page-title">{{ pageTitle }}</h1>
          <p class="page-desc">欢迎进入实验教学与虚拟仿真平台</p>
        </div>

        <div class="header-right">
          <span class="user-name">{{ currentUserName }}</span>
          <button class="logout-btn" @click="logout">退出登录</button>
        </div>
      </header>

      <section class="content">
        <RouterView />
      </section>
    </div>
  </div>
</template>

<style scoped>
.layout {
  display: flex;
  min-height: 100vh;
  background: #f5f7fb;
}

.sidebar {
  width: 240px;
  background: #0f172a;
  color: #fff;
  display: flex;
  flex-direction: column;
  padding: 24px 18px;
  box-sizing: border-box;
}

.brand {
  padding-bottom: 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  margin-bottom: 20px;
}

.brand-title {
  font-size: 20px;
  font-weight: 700;
}

.brand-subtitle {
  font-size: 13px;
  color: #94a3b8;
  margin-top: 6px;
}

.menu {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.menu-item {
  color: #cbd5e1;
  text-decoration: none;
  padding: 12px 14px;
  border-radius: 10px;
  transition: all 0.2s ease;
}

.menu-item:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.menu-item.active {
  background: #2563eb;
  color: #fff;
}

.main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.header {
  height: 72px;
  background: #fff;
  border-bottom: 1px solid #e5e7eb;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.page-title {
  margin: 0;
  font-size: 22px;
  color: #111827;
}

.page-desc {
  margin: 4px 0 0;
  color: #6b7280;
  font-size: 13px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-name {
  color: #374151;
  font-size: 14px;
}

.logout-btn {
  border: none;
  background: #2563eb;
  color: #fff;
  padding: 10px 14px;
  border-radius: 8px;
  cursor: pointer;
}

.logout-btn:hover {
  background: #1d4ed8;
}

.content {
  padding: 24px;
  box-sizing: border-box;
}

@media (max-width: 900px) {
  .layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
  }

  .header {
    height: auto;
    padding: 16px;
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
}
</style>
