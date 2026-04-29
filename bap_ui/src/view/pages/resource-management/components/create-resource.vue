<!--
 * @desc: 新建资源配置
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-11 15:26:04
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-10 17:18:28
-->
<template>
  <el-dialog class="create-resource" :close-on-click-modal="false" :title="typeName + '配额规格'" width="550px" @close="closeDialog" :visible="true">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="110px" ref="form" @submit.native.prevent>
      <el-form-item label="配额规格名称" prop="name">
        <el-input v-model="form.name" auto-complete="off" size="small" placeholder="请输入配额规格名称"></el-input>
      </el-form-item>
      <el-form-item label="CPU" prop="cpu">
        <el-input-number v-model="form.cpu" placeholder="请输入cpu" :precision='2' :min="1" size="small" controls-position="right"></el-input-number><span class="unit">核</span>
      </el-form-item>
      <el-form-item label="内存" prop="memory">
        <el-input-number v-model="form.memory" placeholder="请输入内存" :precision='2' :min="1" size="small" controls-position="right"></el-input-number><span class="unit">G</span>
      </el-form-item>
      <el-form-item label="GPU" prop="gpu">
        <el-input-number v-model="form.gpu" placeholder="请输入gpu" :min="0" :precision='0' size="small" controls-position="right"></el-input-number><span class="unit">张</span>
      </el-form-item>
      <el-form-item label="描述" prop="desc" key="desc">
        <el-input v-model="form.desc" maxlength="512" type="textarea" resize="none" auto-complete="off" size="small" placeholder="请输入描述"></el-input>
      </el-form-item>
    </el-form>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button size="mini" type="primary" @click="submitForm" :loading="submitLaoding">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import ResourceManagement from '@/services/resource-management.service';

export default {
  name: 'CreateResource',
  props: {
    editType: { type: String, default: 'create' },
    specId: { type: String, required: false }
  },
  data() {
    return {
      typeName: '新增',
      submitLaoding: false,
      form: {
        name: '',
        desc: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入配额规格名称', trigger: 'blur' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        cpu: [{ required: true, message: '请输入cpu', trigger: 'blur' }],
        gpu: [{ required: true, message: '请输入gpu', trigger: 'blur' }],
        memory: [{ required: true, message: '请输入内存', trigger: 'blur' }],
      }
    };
  },
  created() {
    this.typeName = this.editType === 'create' ? '创建' : '编辑';
    if (this.editType === 'edit') {
      this.getResourceDetail();
    }
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    // 获取详情
    getResourceDetail() {
      ResourceManagement.getResourceDetail(this.specId).then((res) => {
        this.form = res.data;
      });
    },
    // 关闭
    closeDialog() {
      this.$emit('closeDialog', false);
    },
    // 提交
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        this.operateResource();
      });
    },
    operateResource() {
      this.submitLaoding = true;
      if (this.editType === 'create') {
        ResourceManagement.createResource(this.form).then(() => {
          this.$message({
            showClose: true,
            message: '新增配额规格成功！',
            type: 'success'
          });
          // 关闭弹框
          this.$emit('closeDialog', true);
        }).finally(() => {
          this.submitLaoding = false;
        });
      } else {
        ResourceManagement.editResource(this.form).then(() => {
          this.$message({
            showClose: true,
            message: '配额规格修改成功！',
            type: 'success'
          });
          // 关闭弹框
          this.$emit('closeDialog', true);
        }).finally(() => {
          this.submitLaoding = false;
        });
      }
    }
  }
};
</script>

<style lang="scss" scoped>
.create-resource {
  /deep/ .el-select .el-input,
  /deep/ .el-input-number,
  /deep/ .el-input,
  /deep/ .el-textarea {
    width: 260px !important;
  }
  /deep/ .el-input-number .el-input__inner {
    text-align: left !important;
  }
  .unit {
    margin-left: 10px;
  }
}
</style>

