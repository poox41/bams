<template>
  <header class="top"><div class="brand"><div class="logo">B</div><div>BlueDot <span>Intelligence</span></div></div><div class="status"><div><i class="dot"></i>系统在线</div><div class="user">User: <b>{{ user }}</b></div></div></header>
  <div class="layout">
    <aside><div class="side-title">JUSHI CONTROL</div><nav class="nav"><RouterLink v-for="r in menuRoutes" :key="r.path" :to="r.path"><i>{{ r.meta.icon }}</i>{{ r.meta.title }}</RouterLink></nav><div class="side-note"><b>聚时部署管理</b>页面完整保留，已有接口直接封装；脚本类能力先预留 Mock，后续接入 HTTP 接口即可。</div></aside>
    <main><RouterView /></main>
  </div>
</template>
<script setup>
import { computed } from 'vue'
import { routes } from '@/router'
const user = import.meta.env.VITE_DEFAULT_USER || 'alice'
const menuRoutes = computed(() => routes.filter(r => r.meta?.title))
</script>
