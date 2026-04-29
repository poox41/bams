<!--
 * @desc: 新建资源配置
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-11 15:26:04
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-05 17:21:27
-->
<template>
  <el-dialog class="create-resource" :close-on-click-modal="false" :title="typeName + '模板'" width="550px" @close="closeDialog" :visible="true">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="110px" ref="form" @submit.native.prevent>
      <el-form-item label="模板名称" prop="name">
        <el-input v-model="form.name" auto-complete="off" maxlength="45" size="small" placeholder="请输入模板名称"></el-input>
      </el-form-item>
      <el-form-item label="AI框架" prop="framework_id">
        <el-select size="small" :disabled="!!form.id" clearable v-model="form.framework_id" placeholder="请选择AI框架">
          <el-option v-for="(item) in aiList" :key="item.id" :label="item.name" :value="item.id">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="模板类型" prop="type">
        <el-select size="small" clearable v-model="form.type" placeholder="请选择模板类型">
          <el-option v-for="(item) in templateType" :key="item.id" :label="item.name" :value="item.id">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="模板代码" prop="file_id">
        <el-upload class="upload" action="#" :file-list="fileList" accept=".zip" :http-request="beforeUpload" :limit="1" :on-remove="handleRemove">
          <el-button v-show="!form.file_id" class="checkFile" size="small">选择文件</el-button>
          <el-button v-show="form.file_id" class="checkFile" size="small" @click="handleRemove">重新上传</el-button>
          <!-- <p v-show="form.file_id" slot="tip" class="el-upload__tip" size="small" @click="showDialog">预览</p> -->
          <!-- <div slot="tip" class="el-upload__tip">从代码项目根目录压缩的zip格式压缩包</div> -->
        </el-upload>
      </el-form-item>
      <el-form-item label="版本" prop="version">
        <el-input v-model="form.version" size="small" maxlength="45" placeholder="请输入版本"></el-input>
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input v-model="form.description" maxlength="512" type="textarea" resize="none" auto-complete="off" size="small" placeholder="请输入描述"></el-input>
      </el-form-item>
      <el-form-item label="启用/禁用" prop="status">
        <el-switch v-model="form.status" active-color="#1890FF">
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
    <!-- <CheckFile ref="checkFile" :file_info="form" /> -->
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import TemplateManagement from '@/services/template-management.service'; // eslint-disable-line
import AlgorithmService from '@/services/algorithm-new.service';
import { cloneDeep } from 'lodash';
// import CheckFile from './check-file.vue';

export default {
  name: 'CreateComponent',
  props: {
    editType: { type: String, default: 'create' },
    specId: { type: String, required: false }
  },
  // components: { CheckFile },
  data() {

    return {
      typeName: '新建',
      submitLaoding: false,
      aiList: [],
      fileList: [],
      classify: null,
      templateType: [{
        id: 'algorithm',
        name: '算法模板'
      }, {
        id: 'compress',
        name: '压缩模板'
      }],
      form: {
        name: '',
        status: true,
        framework_id: '',
        file_id: '',
        version: '',
        description: '',
        type: ''
      },
      rules: {
        name: [
          { required: true, message: '请输入模板名称', trigger: 'change' },
          { pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/, message: '名称只能由中英文(可大小写)、数字、. _ - 组成' },
        ],
        framework_id: [{ required: true, message: '请选择AI框架', trigger: 'change' }],
        type: [{ required: true, message: '请选择模板类型', trigger: 'blur' }],
        file_id: [{ required: true, message: '请选择代码模板', trigger: 'blur' }],
        version: [{ required: true, message: '请输入版本', trigger: 'change' }],
      },
      menuList: [],
      props: {
        expandTrigger: 'hover',
        value: 'id',
        label: 'name'
      },
    };
  },
  created() {
    this.typeName = this.editType === 'create' ? '新建' : '编辑';
    this.initAI();
    if (this.editType === 'edit') {
      this.getComDetail();
      this.initMenu();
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
      const temp = await TemplateManagement.getMenu(type) || {};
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
      if (isLt5M > 300) {
        this.$message.error('上传文件大小不能超过 300MB!');
        return;
      }
      const data = await AlgorithmService.fileUpload(file.name, file, {
        headers: {
          'Content-Type': file.type
        }
      });
      this.form.file_id = data.data.file_id;
      this.form.file_info = { name: file.name };
      // try {
      //   const params = await TemplateManagement.preview(this.space.id, data.data.file_id);
      //   this.form = Object.assign({}, this.form, params.data.params_info);
      // } catch (err) {
      //   console.log(err);
      //   this.handleRemove();
      // }

    },
    // 获取详情
    getComDetail() {
      TemplateManagement.getDetail(this.space.id, this.specId).then((res) => {
        const temp = cloneDeep(res.data);
        temp.framework_id = temp.framework.id;
        // temp.status = temp.status === 'enable';
        this.classify = [temp.first_category_id, temp.second_category_id];
        this.fileList = [temp.file_info];
        this.form = temp;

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
      // temp.status = temp.status ? 'enable' : 'unable';
      const {
        name, status, framework_id, file_id, version, description, id, type
      } = temp;
      const params = {
        name,
        status,
        framework_id,
        file_id,
        version,
        description,
        id,
        type
      };
      if (this.editType === 'create') {
        TemplateManagement.create(this.space.id, params).then(() => {
          this.$message({
            showClose: true,
            message: '新增模板成功！',
            type: 'success'
          });
          // 关闭弹框
          this.$emit('closeDialog', true);
        }).finally(() => {
          this.submitLaoding = false;
        });
      } else {
        TemplateManagement.edit(this.space.id, params.id, params).then(() => {
          this.$message({
            showClose: true,
            message: '模板修改成功！',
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

