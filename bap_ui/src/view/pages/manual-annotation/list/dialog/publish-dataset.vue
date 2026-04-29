<!--
 * @Description: 发布数据集
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-17 11:22:28
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-01-19 14:41:11
-->
<template>
    <el-dialog
      class="creat_dataset_box"
      :close-on-click-modal="false"
      title="发布数据集"
      width="540px"
      :visible.sync="datasetStatus"
      :before-close="switchDataSetPopup">
    <!-- content -->
    <el-form
      :model="form"
      :rules="rules"
      label-width="100px"
      ref="form"
      @submit.native.prevent>
      <el-form-item
        label="数据集名称"
        prop="name">
        <el-input
          v-model="form.name"
          auto-complete="off"
          size="small">
        </el-input>
      </el-form-item>
      <!-- 数据类型 -->
      <el-form-item label="数据类型">
        <el-select size="small" v-model="form.data_type" placeholder="请选择数据类型">
          <el-option
            v-for="(item, index) in dataset_type"
            :key="index"
            :label="item.name"
            :value="item.type">
          </el-option>
        </el-select>
      </el-form-item>
      <!-- 服务端地址 -->
      <el-form-item
        label="数据集地址"
        prop="serverAddress">
        <el-input
          v-model="form.serverAddress"
          auto-complete="off"
          size="small"
          placeholder="请输入文件名称">
          <template slot="prepend">{{baseUrl}}</template>
        </el-input>
      </el-form-item>
      <el-form-item label="数据集简介">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="5">
        </el-input>
      </el-form-item>
    </el-form>
    <!-- 按钮 -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="switchDataSetPopup">取 消</el-button>
      <el-button size="mini" :loading="submitLaoding" type="primary" @click="createDataset">确 定</el-button>
    </span>
    </el-dialog>
</template>
<script>
import { get } from 'vuex-pathify';
import ManualAnnotationService from '@/services/manual-annotation.service';

export default {
  props: {
    annotationId: { type: String, default: '' },
  },
  data() {
    return {
      form: {
        name: '',
        description: '',
        data_type: 'unstructured',
        import_method: 'server',
        file_path: '',
      },
      baseUrl: '',
      dataset_type: [
        { name: '非结构化数据', type: 'unstructured' },
      ],
      submitLaoding: false,
      datasetStatus: false,
      rules: {
        name: [
          { required: true, message: '请填写数据集名称', trigger: 'blur' },
          { pattern: /^[a-z0-9-]+$/, message: '名称只能由小写字母、数字和 - 组成' },
        ],
        serverAddress: [
          { required: true, message: '请填写数据集地址', trigger: 'change' }
        ],
      }
    };
  },
  computed: {
    ...get('space/*'),
  },
  mounted() {
    this.baseUrl = `/nfs/dap/data/${this.space.name}/`;
  },
  methods: {
    show() {
      this.datasetStatus = true;
    },
     // 切换发布数据集弹层
    switchDataSetPopup() {
      this.datasetStatus = !this.datasetStatus;
      this.form = {
        name: '',
        description: '',
        data_type: 'unstructured',
        import_method: 'server',
        file_path: '',
      };
    },
    // 发布数据集
    createDataset() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          const dataset = {
            publish_type: 'create',
            name: this.form.name,
            description: this.form.description,
            data_type: 'unstructured',
            import_method: 'server',
            file_path: `${this.baseUrl}${this.form.serverAddress}`,
          };
          this.submitLaoding = true;
          ManualAnnotationService.createDatasets(this.space.id, this.annotationId, dataset).then(() => {
            this.$message({
              showClose: true,
              message: '数据集创建成功！',
              type: 'success'
            });
            this.datasetStatus = false;
          }).finally(() => {
            this.submitLaoding = false;
          });
        }
      });
    },
  }
};
</script>
<style lang="scss" scoped>
  .creat_dataset_box{
    .el-input,.el-textarea{
      width: 280px !important;
    }
  }
</style>
