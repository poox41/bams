<!--
 * @desc: 新建资源配置
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-11 15:26:04
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-13 10:06:54
-->
<template>
  <el-dialog class="create-resource" :close-on-click-modal="false" :title="typeName + '组件'" width="550px" @close="closeDialog" :visible="true">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="110px" ref="form" @submit.native.prevent>
      <el-form-item label="组件名称" prop="name">
        <el-input v-model="form.name" auto-complete="off" maxlength="45" size="small" placeholder="请输入组件名称"></el-input>
      </el-form-item>
      <el-form-item label="AI框架" prop="framework_id">
        <el-select size="small" :disabled="!!form.id" clearable v-model="form.framework_id" placeholder="请选择AI框架">
          <el-option v-for="(item) in aiList" :key="item.id" :label="item.name" :value="item.id">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="组件类型" prop="type">
        <el-select size="small" :disabled="!!form.id" clearable v-model="form.type" placeholder="请选择组件类型" @change="changeType">
          <el-option v-for="(item,i) in typeList" :key="i" :label="item" :value="i">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="模板代码" prop="file_id">
        <el-upload class="upload" action="#" :file-list="fileList" :http-request="beforeUpload" :limit="1" :on-remove="handleRemove">
          <el-button v-show="!form.file_id" class="checkFile" size="small">选择文件</el-button>
          <el-button v-show="form.file_id" class="checkFile" size="small" @click="handleRemove">重新上传</el-button>
          <p v-show="form.file_id" slot="tip" class="el-upload__tip" size="small" @click="showDialog">预览</p>
          <!-- <div slot="tip" class="el-upload__tip">从代码项目根目录压缩的zip格式压缩包</div> -->
        </el-upload>
      </el-form-item>
      <el-form-item label="版本" prop="version">
        <el-input v-model="form.version" size="small" maxlength="45" placeholder="请输入版本"></el-input>
      </el-form-item>
      <el-form-item label="所属分类" prop="classify">
        <el-cascader ref="cascader" :disabled="!form.type" size="small" v-model="classify" :popper-append-to-body="true" clearable :options="menuList" :props="props" placeholder="请选择分类" @change="checkDataSet"></el-cascader>
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input v-model="form.description" maxlength="512" type="textarea" resize="none" auto-complete="off" size="small" placeholder="请输入描述"></el-input>
      </el-form-item>
      <el-form-item label="启用/禁用" prop="status">
        <el-switch v-model="form.status" active-color="#1890FF">
        </el-switch>
      </el-form-item>
      <el-form-item label="是否唯一" prop="is_only_one">
        <el-switch v-model="form.is_only_one" active-color="#1890FF">
        </el-switch>
      </el-form-item>
    </el-form>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button size="mini" type="primary" @click="submitForm" :loading="submitLaoding">
        确 定
      </el-button>
    </span>
    <CheckFile ref="checkFile" :file_info="form" />
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import ComponentsManagement from '@/services/components-management.service';
import AlgorithmService from '@/services/algorithm-new.service';
import { cloneDeep } from 'lodash';
import CheckFile from './check-file.vue';

export default {
  name: 'CreateComponent',
  props: {
    editType: { type: String, default: 'create' },
    specId: { type: String, required: false }
  },
  components: { CheckFile },
  data() {
    const validatePass = (rule, value, callback) => {
      if (!this.form.first_category_id) {
        callback(new Error('请选择所属分类'));
      } else {
        callback();
      }
    };

    return {
      typeName: '新建',
      submitLaoding: false,
      aiList: [],
      typeList: {
        dataSet: "数据组件",
        algorithm: "算法组件",
        train: "训练组件",
        validation: "验证组件"
      },
      fileList: [],
      classify: null,
      form: {
        name: '',
        status: true,
        is_only_one: true,
        framework_id: '',
        type: '',
        file_id: '',
        version: '',
        description: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入组件名称', trigger: 'change' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        framework_id: [{ required: true, message: '请选择AI框架', trigger: 'change' }],
        type: [{ required: true, message: '请选择组件类型', trigger: 'change' }],
        file_id: [{ required: true, message: '请选择代码模板', trigger: 'blur' }],
        version: [{ required: true, message: '请输入版本', trigger: 'change' }],
        classify: [{ required: true, validator: validatePass, trigger: 'change' }],
      },
      menuList: [],
      props: {
        expandTrigger: 'hover',
        value: 'id',
        label: 'name'
      },
    };
  },
  async created() {
    this.typeName = this.editType === 'create' ? '新建' : '编辑';
    this.initAI();
    if (this.editType === 'edit') {
      await this.getComDetail();
      this.initMenu(this.form.type);
    }
    // this.initMenu();
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    showDialog() {
      this.$refs.checkFile.show();
    },
    changeType(type) {
      this.classify = [];
      this.initMenu(type);
    },
    async initMenu(type = '') {
      const temp = await ComponentsManagement.getMenu(type) || {};
      this.menuList = temp.data || [];

      console.log(this.datasetList);
    },
    checkDataSet(v) {
      console.log(v);
      this.form.first_category_id = v[0];// eslint-disable-line
      if (v.length === 2) {
        this.form.second_category_id = v[1];// eslint-disable-line
      }

    },
    async initAI() {
      const temp = await AlgorithmService.AIlist(this.space.id) || {};
      this.aiList = temp.data || [];
    },
    handleRemove() {
      this.form.file_id = '';
      this.fileList = [];
    },
    async beforeUpload({ file }) {
      console.log(file);
      const isLt5M = file.size / 1024 / 1024;
      if (isLt5M > 1) {
        this.$message.error('上传文件大小不能超过1MB!');
        this.handleRemove();
        return;

      }
      const data = await AlgorithmService.fileUpload(file.name, file, {
        headers: {
          'Content-Type': file.type
        }
      });
      this.form.file_id = data.data.file_id;
      this.form.file_info = { name: file.name };
      try {
        const params = await ComponentsManagement.preview(this.space.id, data.data.file_id);
        this.form = Object.assign({}, this.form, params.data.params_info);
      } catch (err) {
        console.log(err);
        this.handleRemove();
      }

    },
    // 获取详情
    getComDetail() {
      return new Promise((resolve) => {
        ComponentsManagement.getDetail(this.space.id, this.specId).then((res) => {
          const temp = cloneDeep(res.data);
          temp.framework_id = temp.framework.id;
          temp.status = temp.status === 'enable';
          this.classify = [temp.first_category_id, temp.second_category_id];
          this.fileList = [temp.file_info];
          this.form = temp;
          resolve();
        });
      });

    },
    // 关闭
    closeDialog() {
      this.$emit('closeDialog', false);
    },
    // 提交
    submitForm() {
      console.log(this.form.file_id);
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        this.operateResource();
      });
    },
    operateResource() {
      this.submitLaoding = true;
      const temp = cloneDeep(this.form);
      temp.status = temp.status ? 'enable' : 'unable';
      const {
        name, first_category_id, second_category_id, status, framework_id, type, file_id, version, description, id, is_only_one, run_params, input_params, output_params
      } = temp;
      const params = {
        first_category_id,
        second_category_id,
        run_params,
        input_params,
        output_params,
        name,
        status,
        framework_id,
        type,
        file_id,
        version,
        description,
        is_only_one,
        id
      };
      if (this.editType === 'create') {
        ComponentsManagement.create(this.space.id, params).then(() => {
          this.$message({
            showClose: true,
            message: '新增组件成功！',
            type: 'success'
          });
          // 关闭弹框
          this.$emit('closeDialog', true);
        }).finally(() => {
          this.submitLaoding = false;
        });
      } else {
        ComponentsManagement.edit(this.space.id, params.id, params).then(() => {
          this.$message({
            showClose: true,
            message: '组件修改成功！',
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
  /deep/ .el-upload {
    display: unset;
    .el-button {
      margin-left: 0;
    }
    .checkFile {
      color: rgba(0, 0, 0, 0.45);
    }
  }

  /deep/ .el-upload__tip {
    position: absolute;
    right: 30px;
    color: #18B073;
    cursor: pointer;
    margin-top: 4px;
  }
  /deep/ .el-upload-list {
    width: min-content;
    margin-left: 30px;
  }
}
</style>

