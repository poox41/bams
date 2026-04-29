<template>
  <div class="license-activate-bg">
    <el-card class="license-activate-card">
      <el-form :model="form" label-width="110px" class="activate-form">
        <el-form-item label="ESN编码">
          <el-input v-model="form.esn" readonly style="width:320px" />
        </el-form-item>
        <el-form-item label="离线授权码" required>
          <el-input
            type="textarea"
            v-model="form.license"
            :autosize="{ minRows: 10, maxRows: 18 }"
            placeholder="请粘贴授权码"
            style="width:100%;font-family:Menlo,monospace;font-size:15px;"
          />
          <div class="tips">
            您可以
            <a href="http://14.103.139.131:40008/license/register" target="_blank">申请授权码</a>
            ，并将授权码粘贴到上面的输入框中。
          </div>
        </el-form-item>
      </el-form>
      <div class="action-row">
        <el-button @click="cancel">取消</el-button>
        <el-button type="primary" :loading="loading" @click="activateLicense">立即激活</el-button>
      </div>
    </el-card>
  </div>
</template>

<script>
import { getLicenseStatus, activateLicenseAPI } from '@/services/license.service';

export default {
  name: 'LicenseActivate',
  data() {
    return {
      loading: false,
      form: {
        esn: '',
        license: '',
      },
    };
  },
  async created() {
    try {
      const { data } = await getLicenseStatus();
      this.form.esn = data.clusterCode || '';
    } catch (e) {
      this.form.esn = '';
    }
  },
  methods: {
    cancel() {
      this.$router.back();
    },
    async activateLicense() {
      const license = this.form.license && this.form.license.trim();
      if (!license) {
        this.$message.warning('请粘贴授权码');
        return;
      }
      this.loading = true;
      try {
        const res = await activateLicenseAPI(license);
        if (res.data && res.data.status === true) {
          this.$message.success('激活成功！');
          // 强制刷新页面，让 license 横幅等立即生效
          window.location.reload();
        } else {
          this.$message.error(res.data && res.data.msg ? res.data.msg : '激活失败');
        }
      } catch (e) {
        this.$message.error('激活失败，请检查授权码或网络');
        // 可选：console.log('激活报错', e);
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>

<style scoped>
.license-activate-bg {
  min-height: 100vh;
  background: #f5f8fc;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding-top: 72px;
}
.license-activate-card {
  width: 900px;
  border-radius: 18px;
  margin: 0 auto;
  box-shadow: 0 8px 36px 0 #c9d6ec44, 0 2.5px 11px 0 #dae3f544;
  padding: 48px 40px 18px 40px;
}
.activate-form {
  /* 可按需自定义间距 */
}
.tips {
  color: #888;
  font-size: 13px;
  margin-top: 8px;
}
.action-row {
  text-align: right;
  margin-top: 18px;
}
</style>
