<template>
  <div style="padding:24px;">
    <el-card>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div style="display:flex;gap:12px;align-items:center;">
          <span style="font-size:18px;font-weight:600;">监控目标</span>
          <el-select v-model="q.env" placeholder="环境" style="width:120px" @change="load">
            <el-option label="全部" value=""/>
            <el-option label="dev" value="dev"/>
            <el-option label="test" value="test"/>
            <el-option label="staging" value="staging"/>
            <el-option label="prod" value="prod"/>
          </el-select>
          <el-select v-model="q.status" placeholder="状态" style="width:120px" @change="load">
            <el-option label="全部" :value="''"/>
            <el-option label="正常" :value="'1'"/>
            <el-option label="异常" :value="'0'"/>
          </el-select>
          <el-button @click="load" :loading="loading">刷新</el-button>
        </div>
        <div style="display:flex;gap:8px;">
          <el-button @click="$router.push('/monitor/contacts')">联系人管理</el-button>
          <el-button type="primary" @click="openEdit()">新增目标</el-button>
        </div>
      </div>

      <el-table :data="list" v-loading="loading" style="width:100%;margin-top:16px;">
        <el-table-column label="名称/环境" min-width="180">
          <template #default="{ row }">
            <div style="font-weight:600;">{{ row.name }}</div>
            <div style="color:#999;">{{ row.env }}</div>
          </template>
        </el-table-column>
        <el-table-column label="URL" min-width="260">
          <template #default="{ row }">
            <a :href="row.url" target="_blank">{{ row.url }}</a>
          </template>
        </el-table-column>
        <el-table-column label="期望码" width="90" prop="expected_code"/>
        <el-table-column label="间隔(s)" width="90" prop="interval_seconds"/>
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="row.last_status===1?'success':row.last_status===0?'danger':'info'">
              {{ row.last_status===1?'正常':row.last_status===0?'异常':'未检测' }}
            </el-tag>
            <div style="color:#999;font-size:12px;">{{ row.last_message || '-' }}</div>
          </template>
        </el-table-column>
        <el-table-column label="最近检查" width="180">
          <template #default="{ row }">
            {{ formatDate(row.last_checked_at) }}
          </template>
        </el-table-column>
        <el-table-column label="启用" width="90">
          <template #default="{ row }">
            <el-switch :model-value="!!row.enabled" @change="toggleEnable(row,$event)"/>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openSubs(row)">订阅</el-button>
            <el-button size="small" @click="checkOnce(row)" :loading="checkingId===row.id">检测</el-button>
            <el-button size="small" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="del(row)" plain>删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div style="margin-top:16px;text-align:right;">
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

    <!-- 新增/编辑 -->
    <el-dialog v-model="editVisible" :title="editForm.id?'编辑目标':'新增目标'" width="560px">
      <el-form :model="editForm" label-width="110px">
        <el-form-item label="名称">
          <el-input v-model="editForm.name" placeholder="如：本地Demo站"/>
        </el-form-item>
        <el-form-item label="环境">
          <el-select v-model="editForm.env" placeholder="请选择环境" style="width:100%">
            <el-option label="dev" value="dev"/>
            <el-option label="test" value="test"/>
            <el-option label="staging" value="staging"/>
            <el-option label="prod" value="prod"/>
          </el-select>
        </el-form-item>
        <el-form-item label="URL">
          <el-input v-model="editForm.url" placeholder="http(s)://..."/>
        </el-form-item>
        <el-form-item label="请求方法">
          <el-select v-model="editForm.method" style="width:100%">
            <el-option label="GET" value="GET"/>
            <el-option label="POST" value="POST"/>
            <el-option label="HEAD" value="HEAD"/>
          </el-select>
        </el-form-item>
        <el-form-item label="期望状态码">
          <el-input v-model.number="editForm.expectedCode" placeholder="200" type="number"/>
        </el-form-item>
        <el-form-item label="自定义请求头">
          <el-input v-model="editForm.headersJson" type="textarea" :rows="3" placeholder='可填 JSON，如 {"Authorization":"Bearer xxx"}'/>
        </el-form-item>
        <el-form-item label="间隔(秒)">
          <el-input v-model.number="editForm.intervalSeconds" type="number" placeholder="60"/>
        </el-form-item>
        <el-form-item label="启用">
          <el-switch v-model="editForm.enabled"/>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible=false">取消</el-button>
        <el-button type="primary" @click="save" :loading="saving">保存</el-button>
      </template>
    </el-dialog>

    <!-- 订阅管理 -->
    <el-drawer v-model="subsVisible" title="订阅管理" size="520px">
      <div v-if="targetForSubs">
        <div style="margin-bottom:8px;color:#666;">
          目标：<b>{{ targetForSubs.name }}</b>（{{ targetForSubs.env }}）
        </div>
        <el-select v-model="selectedContactId" placeholder="选择联系人" style="width:100%;margin-bottom:8px;">
          <el-option v-for="c in contacts" :key="c.id" :label="`${c.name} <${c.email}>`" :value="c.id"/>
        </el-select>
        <el-button type="primary" @click="bindContact" :disabled="!selectedContactId">添加订阅</el-button>

        <el-table :data="subs" style="width:100%;margin-top:12px;">
          <el-table-column label="联系人" min-width="220">
            <template #default="{ row }">
              <div style="font-weight:600;">{{ row.name }}</div>
              <div style="color:#999;">{{ row.email }}</div>
            </template>
          </el-table-column>
          <el-table-column label="启用" width="100">
            <template #default="{ row }">
              <el-tag :type="row.enabled ? 'success':'info'">{{ row.enabled ? '启用':'禁用' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button size="small" type="danger" plain @click="unbind(row)">移除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getTargets, createTarget, updateTarget, deleteTarget, checkTargetOnce,
  getContacts, getSubscriptions, addSubscription, removeSubscription
} from '@/services/monitor.service'

const loading = ref(false)
const list = ref([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const q = reactive({ env: '', status: '' })
const checkingId = ref(null)

// 编辑
const editVisible = ref(false)
const saving = ref(false)
const editForm = reactive({
  id: null, name: '', env: '', url: '', method: 'GET',
  expectedCode: 200, headersJson: '', intervalSeconds: 60, enabled: true
})

// 订阅
const subsVisible = ref(false)
const targetForSubs = ref(null)
const contacts = ref([])
const subs = ref([])
const selectedContactId = ref(null)

function formatDate(v) {
  if (!v) return '-'
  const d = new Date(v)
  return isNaN(d.getTime()) ? '-' : d.toLocaleString('zh-CN', { hour12:false })
}

async function load() {
  loading.value = true
  try {
    const { data } = await getTargets({ page: page.value, pageSize: pageSize.value, env: q.env, status: q.status })
    list.value = data.data.list || []
    total.value = data.data.total || 0
  } finally {
    loading.value = false
  }
}

function openEdit(row) {
  if (row) {
    editForm.id = row.id
    editForm.name = row.name
    editForm.env = row.env
    editForm.url = row.url
    editForm.method = row.method
    editForm.expectedCode = row.expected_code
    editForm.headersJson = row.headers ? row.headers : ''
    editForm.intervalSeconds = row.interval_seconds
    editForm.enabled = !!row.enabled
  } else {
    editForm.id = null
    editForm.name = ''
    editForm.env = ''
    editForm.url = ''
    editForm.method = 'GET'
    editForm.expectedCode = 200
    editForm.headersJson = ''
    editForm.intervalSeconds = 60
    editForm.enabled = true
  }
  editVisible.value = true
}

async function save() {
  if (!editForm.name || !editForm.env || !editForm.url) {
    ElMessage.warning('请完整填写名称/环境/URL')
    return
  }
  let headersObj = null
  if (editForm.headersJson && editForm.headersJson.trim()) {
    try { headersObj = JSON.parse(editForm.headersJson) } catch (e) {
      ElMessage.error('自定义请求头 JSON 解析失败')
      return
    }
  }
  const payload = {
    name: editForm.name,
    env: editForm.env,
    url: editForm.url,
    method: editForm.method,
    expectedCode: editForm.expectedCode,
    headers: headersObj,
    intervalSeconds: editForm.intervalSeconds,
    enabled: !!editForm.enabled
  }
  saving.value = true
  try {
    if (editForm.id) await updateTarget(editForm.id, payload)
    else await createTarget(payload)
    ElMessage.success('已保存')
    editVisible.value = false
    load()
  } finally {
    saving.value = false
  }
}

async function del(row) {
  await ElMessageBox.confirm(`确定删除「${row.name}」?`, '提示', { type: 'warning' })
  await deleteTarget(row.id)
  ElMessage.success('已删除')
  load()
}

async function toggleEnable(row, val) {
  await updateTarget(row.id, { enabled: !!val })
  ElMessage.success('已更新')
  load()
}

async function checkOnce(row) {
  checkingId.value = row.id
  try {
    await checkTargetOnce(row.id)
    ElMessage.success('已触发检测')
    setTimeout(load, 600) // 给后端一次落库时间
  } catch (e) {
    ElMessage.error('检测失败：' + (e.response?.data?.message || e.message));
  } finally {
    checkingId.value = null
  }
}

async function openSubs(row) {
  targetForSubs.value = row
  subsVisible.value = true
  selectedContactId.value = null
  const resC = await getContacts()
  contacts.value = resC.data.data || []
  const resS = await getSubscriptions(row.id)
  subs.value = resS.data.data || []
}

async function bindContact() {
  await addSubscription({ targetId: targetForSubs.value.id, contactId: selectedContactId.value })
  ElMessage.success('已添加订阅')
  const res = await getSubscriptions(targetForSubs.value.id)
  subs.value = res.data.data || []
}

async function unbind(row) {
  await removeSubscription(row.id)
  ElMessage.success('已移除')
  const res = await getSubscriptions(targetForSubs.value.id)
  subs.value = res.data.data || []
}

onMounted(load)
</script>
