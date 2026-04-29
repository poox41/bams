<!--
 * @Description: 创建模型仓库
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-22 14:50:40
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-03-14 10:00:45
-->
<template>
  <el-dialog class="create-resource" :close-on-click-modal="false" :title="typeName + '模型'" width="550px" @close="closeDialog" :visible="true">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <el-form-item label="模型名称" prop="model_name">
        <el-input v-model="form.model_name" auto-complete="off" :maxlength="46" size="small" placeholder="请输入模型名称"></el-input>
      </el-form-item>
      <el-form-item label="模型类型" prop="model_type" key="model_type">
        <el-select :disabled="this.editType !== 'create'" v-model="form.model_type" placeholder="请选择模型类型" size="small">
          <el-option v-for="(item, index) in modelType" :key="index" :label="item.name" :value="item.type">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="描述" prop="desc"  key="desc">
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
import ModelRepository from '@/services/model-repository.service'; // eslint-disable-line

export default {
  name: 'CreateResource',
  props: {
    editType: { type: String, default: 'create' },
    repoId: { type: String, default: '' },
  },
  data() {
    return {
      typeName: '新增',
      submitLaoding: false,
      form: {
        model_name: '',
        model_type: '',
        desc: ''
      },
      modelType: [
        { name: '图片检测', type: 'img_detect' },
        { name: '图片分类', type: 'img_classification' },
        { name: '文本检测', type: 'text_detect' },
      ],
      rules: {
        model_name: [
          { required: true, message: '请输入模型名称', trigger: 'blur' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        model_type: [{ required: true, message: '请选择模型类型', trigger: 'change' }]
      }
    };
  },
  created() {
    this.typeName = this.editType === 'create' ? '创建' : '编辑';
    if (this.editType === 'edit') {
      this.getModelDetail();
    }
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    // 关闭
    closeDialog() {
      this.$emit('closeDialog', false);
    },
    // 获取详情
    getModelDetail() {
      ModelRepository.getModelDetail(this.space.id, this.repoId).then((res) => {
        this.form = res.data;
      });
    },
    // 提交
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        this.operateModel();
      });
    },
    operateModel() {
      this.submitLaoding = true;
      if (this.editType === 'create') {
        ModelRepository.createModel(this.space.id, this.form).then(() => {
          this.$message({
            showClose: true,
            message: '模型创建成功！',
            type: 'success'
          });
          // 关闭弹框
          this.$emit('closeDialog', true);
        }).finally(() => {
          this.submitLaoding = false;
        });
      } else {
        ModelRepository.editModel(this.space.id, this.repoId, this.form).then(() => {
          this.$message({
            showClose: true,
            message: '模型修改成功！',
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
  /deep/ .el-select .el-input, /deep/ .el-input-number, /deep/ .el-input, /deep/  .el-textarea {
    width: 280px !important;
  }
  /deep/ .el-input-number .el-input__inner {
    text-align: left !important;
  }
}
</style>

