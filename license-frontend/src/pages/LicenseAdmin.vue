<template>
  <div style="padding: 32px">
    <el-card>
      <div
        style="
          display: flex;
          justify-content: space-between;
          align-items: center;
        "
      >
        <span style="font-size: 20px; font-weight: 500">License 列表管理</span>
        <el-button type="primary" @click="logout">退出登录</el-button>
      </div>
      <el-table
        :data="licenseList"
        style="width: 100%; margin-top: 20px"
        v-loading="loading"
        row-key="id"
      >
        <el-table-column prop="name" label="申请人姓名" width="120" />
        <el-table-column prop="company" label="公司名称" width="160" />
        <el-table-column prop="phone" label="电话号码" width="130" />
        <el-table-column prop="email" label="邮箱" width="180" />
        <el-table-column prop="cluster_code" label="集群码" width="140" />
        <el-table-column prop="product" label="选择的产品" width="100" />
        <el-table-column prop="note" label="备注" width="120" />
        <el-table-column prop="expire_at" label="许可证到期时间" width="150">
          <template #default="{ row }">
            {{ formatDate(row.expire_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 0 ? 'warning' : 'success'">
              {{ statusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 0"
              size="small"
              @click="confirmLicense(row)"
              >确认授权</el-button
            >
            <el-button size="small" @click="viewDetail(row)"
              >查看详情</el-button
            >
          </template>
        </el-table-column>
      </el-table>
      <div style="margin: 24px 0 0; text-align: right">
        <el-pagination
          background
          layout="prev, pager, next, total"
          :total="pagination.total"
          :page-size="pagination.pageSize"
          :current-page="pagination.page"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 详情对话框 -->
    <!-- 详情对话框 -->
    <el-dialog
      v-model="showDetail"
      title="License 详情"
      width="520px"
      class="license-detail-dialog"
      :close-on-click-modal="false"
    >
      <el-descriptions
        v-if="currentLicense"
        :column="1"
        border
        class="license-descriptions"
        label-class-name="desc-label"
        content-class-name="desc-content"
      >
        <el-descriptions-item label="申请人姓名">{{
          currentLicense.name || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="公司名称">{{
          currentLicense.company || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="电话号码">{{
          currentLicense.phone || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{
          currentLicense.email || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="集群码">
          <span style="word-break: break-all">{{
            currentLicense.cluster_code || "-"
          }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="选择的产品">{{
          currentLicense.product || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="备注">{{
          currentLicense.note || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="许可证到期时间">{{
          formatDate(currentLicense.expire_at)
        }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="currentLicense.status === 0 ? 'warning' : 'success'">
            {{ statusText(currentLicense.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="注册时间">{{
          formatDate(currentLicense.createdAt)
        }}</el-descriptions-item>
        <el-descriptions-item label="授权码">
          <div style="display: flex; align-items: center">
            <el-input
              v-model="currentLicense.base64Code"
              readonly
              style="flex: 1; margin-right: 6px"
              size="small"
              placeholder="暂无授权码"
            />
            <el-button
              type="primary"
              icon="el-icon-document-copy"
              size="small"
              @click="copyCode(currentLicense.base64Code)"
              :disabled="!currentLicense.base64Code"
              >复制</el-button
            >
          </div>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from 'element-plus'
import {
  fetchLicensePage,
  updateLicenseStatus,
  fetchLicenseDetail,
} from "@/services/license.service";

const licenseList = ref([]);
const pagination = ref({
  page: 1,
  pageSize: 10,
  total: 0,
});
const loading = ref(false);

const showDetail = ref(false);
const currentLicense = ref(null);
const router = useRouter();

function statusText(status) {
  if (status === 0) return "待授权";
  if (status === 1) return "已授权";
  return "-";
}
function formatDate(str) {
  if (!str) return "-";
  return new Date(str).toLocaleString("zh-CN", { hour12: false });
}

async function loadList() {
  loading.value = true;
  try {
    // 注意page后端从0开始，前端分页组件从1开始
    const params = { page: pagination.value.page - 1 };
    const { data } = await fetchLicensePage(params);
    licenseList.value = (data.content || []).map((item) => ({
      id: item.id,
      name: item.username,
      company: item.company,
      phone: item.phone,
      email: item.email,
      cluster_code: item.clusterCode,
      product: item.productName,
      note: item.description,
      expire_at: item.expiryTime,
      status: item.status,
      createdAt: item.createdTime,
      base64Code: item.base64Code || "",
    }));
    pagination.value.total = data.totalElements;
  } finally {
    loading.value = false;
  }
}

onMounted(loadList);

function handlePageChange(page) {
  pagination.value.page = page;
  loadList();
}

async function viewDetail(row) {
  // 可选：用详情接口拉详情，这里直接展示row
  // const { data } = await fetchLicenseDetail(row.id)
  // currentLicense.value = {...row, ...data}
  currentLicense.value = row;
  showDetail.value = true;
}
async function confirmLicense(row) {
  // 可选：接口 PATCH 授权
  await updateLicenseStatus(row.id, { status: 1 }); // 具体参数以接口为准
  loadList();
}
function logout() {
  router.push("/login");
}
// 新增：复制功能
function copyCode(code) {
  if (!code) return;
  navigator.clipboard
    .writeText(code)
    .then(() => {
      ElMessage.success('已复制到剪贴板')
      // this.$message({
      //     message: '已复制到剪贴板',
      //     type: 'success'
      //   });
    })
    .catch(() => {
      // ElMessage.error('复制失败，请手动复制')
      // this.$message({
      //     message: '复制失败，请手动复制',
      //     type: 'warning'
      //   });
    });
}
</script>
