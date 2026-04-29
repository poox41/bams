<template>
  <div style="padding:24px;">
    <el-card>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:18px;font-weight:600;">联系人</span>
        <el-button type="primary" @click="openEdit()">新增联系人</el-button>
      </div>

      <el-table :data="list" v-loading="loading" style="width:100%;margin-top:12px;">
        <el-table-column label="姓名/邮箱" min-width="240">
          <template #default="{ row }">
            <div style="font-weight:600;">{{ row.name }}</div>
            <div style="color:#999;">{{ row.email }}</div>
          </template>
        </el-table-column>
        <el-table-column label="启用" width="120">
          <template #default="{ row }">
            <el-switch :model-value="!!row.enabled" @change="toggle(row,$event)"/>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" plain @click="del(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="editVisible" :title="edit.id?'编辑联系人':'新增联系人'" width="460px">
      <el-form :model="edit" label-width="90px">
        <el-form-item label="姓名">
          <el-input v-model="edit.name" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="edit.email" />
        </el-form-item>
        <el-form-item label="启用">
          <el-switch v-model="edit.enabled"/>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible=false">取消</el-button>
        <el-button type="primary" @click="save" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getContacts, createContact, updateContact, deleteContact } from '@/services/monitor.service'

const loading = ref(false)
const list = ref([])

const editVisible = ref(false)
const saving = ref(false)
const edit = reactive({ id:null, name:'', email:'', enabled:true })

async function load() {
  loading.value = true
  try {
    const { data } = await getContacts()
    list.value = data.data || []
  } finally {
    loading.value = false
  }
}

function openEdit(row) {
  if (row) {
    edit.id = row.id
    edit.name = row.name
    edit.email = row.email
    edit.enabled = !!row.enabled
  } else {
    edit.id = null
    edit.name = ''
    edit.email = ''
    edit.enabled = true
  }
  editVisible.value = true
}

async function save() {
  if (!edit.name || !edit.email) {
    ElMessage.warning('请填写姓名和邮箱')
    return
  }
  saving.value = true
  try {
    if (edit.id) await updateContact(edit.id, { name: edit.name, email: edit.email, enabled: !!edit.enabled })
    else await createContact({ name: edit.name, email: edit.email, enabled: !!edit.enabled })
    ElMessage.success('已保存')
    editVisible.value = false
    load()
  } finally {
    saving.value = false
  }
}

async function del(row) {
  await ElMessageBox.confirm(`确定删除「${row.name}」?`, '提示', { type:'warning' })
  await deleteContact(row.id)
  ElMessage.success('已删除')
  load()
}

async function toggle(row, val) {
  await updateContact(row.id, { enabled: !!val })
  ElMessage.success('已更新')
  load()
}

onMounted(load)
</script>
