<template>
  <div style="padding:24px;">
    <el-card>
      <div style="display:flex;gap:12px;align-items:center;">
        <span style="font-size:18px;font-weight:600;">告警历史</span>
        <el-input v-model="q.targetId" placeholder="按 targetId 过滤（可选）" style="width:220px"/>
        <el-button @click="load" :loading="loading">查询</el-button>
      </div>
      <el-table :data="list" v-loading="loading" style="width:100%;margin-top:12px;">
        <el-table-column prop="target_id" label="TargetId" width="100"/>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status===1?'success':'danger'">{{ row.status===1?'正常':'异常' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="response_ms" label="耗时(ms)" width="120"/>
        <el-table-column prop="message" label="信息" min-width="360"/>
        <el-table-column label="时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
      <div style="text-align:right;margin-top:12px;">
        <el-pagination
          background
          layout="prev, pager, next, total"
          :current-page="page"
          :page-size="pageSize"
          :total="total"
          @current-change="(p)=>{page=p;load();}"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getAlerts } from '@/services/monitor.service'

const loading = ref(false)
const list = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const q = reactive({ targetId: '' })

function formatDate(v) {
  if (!v) return '-'
  const d = new Date(v)
  return isNaN(d.getTime()) ? '-' : d.toLocaleString('zh-CN', { hour12:false })
}

async function load() {
  loading.value = true
  try {
    const { data } = await getAlerts({ page: page.value, pageSize: pageSize.value, targetId: q.targetId || undefined })
    list.value = data.data.list || []
    total.value = data.data.total || 0
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>
