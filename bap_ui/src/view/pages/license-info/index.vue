<template>
  <div class="license-info-bg">
    <el-card class="license-info-card" shadow="always">
      <div class="info-title">License 详细信息</div>
      <div v-if="loading" class="loading-row">
        <i class="el-icon-loading"></i> 正在加载...
      </div>
      <div v-else>
        <template v-if="status">
          <table class="license-detail-table">
            <tr>
              <td class="label">授权主体</td>
              <td>{{ detail.subject }}</td>
            </tr>
            <tr>
              <td class="label">产品名称</td>
              <td>{{ detail.consumerType }}</td>
            </tr>
            <tr>
              <td class="label">授权时间</td>
              <td>{{ formatDate(detail.issued) }}</td>
            </tr>
            <tr>
              <td class="label">到期时间</td>
              <td>{{ formatDate(detail.notAfter) }}</td>
            </tr>
            <tr>
              <td class="label">授权说明</td>
              <td>{{ detail.info }}</td>
            </tr>
          </table>
        </template>
        <template v-else>
          <div class="unlicensed-row">
            <i class="el-icon-warning"></i>
            <span>系统未获得授权，请联系管理员或上传 license 文件。</span>
          </div>
        </template>
        <div style="margin-top:24px;text-align:right;">
          <el-button type="primary" @click="goBack">重新处理License</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { getLicenseStatus } from '@/services/license.service';

export default {
  name: 'LicenseInfo',
  data() {
    return {
      status: false,
      detail: {},
      loading: true,
    };
  },
  async created() {
    try {
      const { data } = await getLicenseStatus();
      this.status = !!(data.status && data.content);
      this.detail = data.content || {};
    } catch (e) {
      this.status = false;
      this.detail = {};
    } finally {
      this.loading = false;
    }
  },
  methods: {
    goBack() {
      this.$router.push({ name: 'LicenseActivate' });
    },
    formatDate(dateStr) {
      if (!dateStr) return '-';
      // 兼容格式化为北京时间
      const date = new Date(dateStr);
      if (isNaN(date.getTime())) return '-';
      return date.toLocaleString('zh-CN', { hour12: false });
    }
  }
};
</script>

<style scoped>
/* ...你的样式原样保留... */
.license-info-bg {
  min-height: 100vh;
  background: #f5f8fc;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding-top: 52px;
}
.license-info-card {
  min-width: 520px;
  max-width: 700px;
  border-radius: 18px;
  margin-top: 58px;
  box-shadow: 0 8px 36px 0 #c9d6ec44, 0 2.5px 11px 0 #dae3f544;
  padding-bottom: 16px;
}
.info-title {
  font-size: 26px;
  font-weight: 700;
  color: #1849ab;
  margin-bottom: 16px;
  letter-spacing: 1.2px;
  text-align: left;
  padding-left: 6px;
}
.license-detail-table {
  width: 100%;
  border-collapse: collapse;
  margin: 0 auto;
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px #e0e7ef30;
}
.license-detail-table td {
  padding: 14px 12px;
  border-bottom: 1px solid #eef0f3;
  font-size: 15px;
}
.license-detail-table .label {
  background: #f5f8fc;
  color: #1849ab;
  font-weight: 600;
  width: 120px;
  text-align: right;
  letter-spacing: .3px;
}
.license-detail-table tr:last-child td {
  border-bottom: none;
}
.loading-row {
  padding:24px 0;text-align:center;color:#999;font-size:16px;
}
.unlicensed-row {
  padding:32px 0;text-align:center;font-size:16px;color:#f56c6c;
}
.unlicensed-row .el-icon-warning {
  font-size:22px;margin-right:6px;vertical-align:middle;
}
</style>
