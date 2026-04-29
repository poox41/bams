<!--
 * @Description: 发布数据集
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-12 15:33:03

 * @LastEditors: Tentel
 * @LastEditTime: 2022-11-09 14:07:02

-->
<template>
  <el-dialog class="pubslish-dataset" :close-on-click-modal="false" title="发布数据集" width="680px" :visible.sync="datasetStatus" :before-close="closeDialog">
    <!-- content -->
    <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent>
      <!-- 数据类型 -->
      <el-form-item label="数据类型" prop="data_type">
        <el-radio-group disabled v-model="form.data_type" @change="dataTypeChange">
          <el-radio label="text">文本</el-radio>
          <el-radio label="image">图片</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="标注类型" prop="annotation_type">
        <el-radio-group disabled v-model="form.annotation_type" v-if="form.data_type === 'image'">
          <el-radio label="img_detect">图片检测</el-radio>
          <el-radio label="img_classification">图片分类</el-radio>
          <el-radio label="text_detect">文本检测</el-radio>
        </el-radio-group>
        <el-radio-group v-model="form.annotation_type" v-else>
          <el-radio label="text_classification">文本分类</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="发布方式" prop="publish_method">
        <el-radio-group v-model="form.publish_method" @change="publishTypeChange">
          <el-radio label="exist">现有数据集</el-radio>
          <el-radio label="new">新建数据集</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="数据集名称" prop="name" key="nameExit" v-if="form.publish_method !== 'new'">
        <el-select v-model="form.name" filterable placeholder="请选择数据集名称" size="small">
          <el-option v-for="item in datasetList" :key="item.name" :label="item.name" :value="item.name">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="数据集名称" prop="name" v-if="form.publish_method === 'new'" key="name">
        <el-input v-model="form.name" placeholder="请输入数据集名称" size="small"></el-input>
      </el-form-item>
      <el-form-item label="版本号" prop="version">
        <el-input v-model="form.version" maxlength="45" auto-complete="off" placeholder="请输入版本号" size="small"></el-input>
      </el-form-item>
      <el-form-item label="标注格式" prop="label_format" key="label_format">
        <el-select v-model="form.label_format" placeholder="请选择标注格式" size="small">
          <el-option v-for="(item, index) in label_format_show" :key="index" :label="item.name" :value="item.type">
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="数据集分配" v-if="form.label_format !== 'ImageFolder'"  class="form-group-ratio" prop="ratio_format" key="ratio_format">
        <el-form-item class="ratio-train" label="训练集" label-width="85px" prop="ratio.train" key="ratiotrain">
          <el-input v-model="form.ratio.train" size="mini" oninput="value=value.replace(/[^\d]/g,'')">
            <template slot="append">%</template>
          </el-input>
        </el-form-item>
        <el-form-item  class="ratio-valid" label="验证集" label-width="70px" prop="ratio.valid" key="ratiovalid">
          <el-input v-model="form.ratio.valid" size="mini" oninput="value=value.replace(/[^\d]/g,'')">
            <template slot="append">%</template>
          </el-input>
        </el-form-item>
        <el-form-item class="ratio-test" label="测试集" label-width="70px" prop="ratio.test" key="ratiotest">
          <el-input v-model="form.ratio.test" size="mini" oninput="value=value.replace(/[^\d]/g,'')">
            <template slot="append">%</template>
          </el-input>
        </el-form-item>
      </el-form-item>
      <el-form-item label="备注" prop="description" key="description" v-if="form.publish_method === 'new'">
        <el-input v-model="form.description" maxlength="512" type="textarea" resize="none" auto-complete="off" size="small" placeholder="请输入备注">
        </el-input>
      </el-form-item>
    </el-form>
    <!-- 按钮 -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button size="mini" :loading="submitLaoding" type="primary" @click="createDataset">确 定</el-button>
    </span>
  </el-dialog>
</template>
<script>
import { get } from 'vuex-pathify';
import WorkSpaceService from '@/services/work-space.service';

export default {
  props: {
    annotationId: { type: String, default: '' },
    annotationDetail: { type: Object, default: () => { } }
  },
  data() {
    const checkName = (rule, value, callback) => { // eslint-disable-line
      if (this.form.publish_method === 'new') {
        if (!value) {
          return callback(new Error('请输入数据集名称'));
        }
        const pattern = /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/;
        if (pattern.test(value)) {
          return callback();
        }
        return callback(new Error('名称只能由中英文(可大小写)、数字、. _ - 组成'));
      }
      // this.form.publish_method !== 'new'
      if (!value) {
        return callback(new Error('请选择数据集名称'));
      }
      return callback();
    };
    const checkTrain= (rule, value, callback) => { // eslint-disable-line
      if (value === '' && this.form.ratio.valid === '' && this.form.ratio.test === '') {
        return callback();
      }
      const train = value ? Number(value) : '';
      const valid = this.form.ratio.valid ? Number(this.form.ratio.valid) : '';
      const test = this.form.ratio.test ? Number(this.form.ratio.test) : '';
      this.$refs.form.clearValidate(['ratio.valid', 'ratio.test']);
      if (test > valid || test > train || valid > train) {
        return callback(new Error('需要保证测试集<=验证集<=训练集'));
      } if ((train + valid + test) !== 100) {
        return callback(new Error('训练集、验证集、测试集相加只能为100'));
      }
      return callback();
    };
    const checkValid= (rule, value, callback) => { // eslint-disable-line
      if (value === '' && this.form.ratio.train === '' && this.form.ratio.test === '') {
        return callback();
      }
      const train = this.form.ratio.train ? Number(this.form.ratio.train) : 0;
      const valid = value ? Number(value) : '';
      const test = this.form.ratio.test ? Number(this.form.ratio.test) : '';
      this.$refs.form.clearValidate(['ratio.train', 'ratio.test']);
      if (test > valid || test > train || valid > train) {
        return callback(new Error('需要保证测试集<=验证集<=训练集'));
      } if ((train + valid + test) !== 100) {
        return callback(new Error('训练集、验证集、测试集相加只能为100'));
      }
      return callback();
    };
    const checkTest= (rule, value, callback) => { // eslint-disable-line
      if (value === '' && this.form.ratio.train === '' && this.form.ratio.valid === '') {
        return callback();
      }
      const train = this.form.ratio.train ? Number(this.form.ratio.train) : 0;
      const valid = this.form.ratio.valid ? Number(this.form.ratio.valid) : '';
      const test = value ? Number(value) : '';
      this.$refs.form.clearValidate(['ratio.train', 'ratio.valid']);
      if (test > valid || test > train || valid > train) {
        return callback(new Error('需要保证测试集<=验证集<=训练集'));
      } if ((train + valid + test) !== 100) {
        return callback(new Error('训练集、验证集、测试集相加只能为100'));
      }

      return callback();
    };
    return {
      form: {
        name: '',
        data_type: '',
        annotation_type: '',
        publish_method: 'exist',
        version: '',
        label_format: '',
        description: '',
        ratio: {
          train: '',
          valid: '',
          test: ''
        }
      },
      datasetList: [],
      label_format_show: [],
      // 标注格式
      label_format: [
        { name: 'YOLOv5 txt格式', type: 'YOLOv5 txt' },
        { name: 'COCO json格式', type: 'COCO json' },
        { name: 'VOC xml格式', type: 'VOC xml' },
        { name: 'VOC2017 txt格式', type: 'VOC2017 txt' }

        // { name: '其他', type: 'other' }
      ],
      // 图片分类标注格式
      label_format_classification: [
        { name: 'ImageFolder格式', type: 'ImageFolder' },
        // { name: '其他', type: 'other' }
      ],
      submitLaoding: false,
      datasetStatus: false,
      rules: {
        data_type: [{ required: true, message: '请选择数据类型', trigger: 'change' }],
        annotation_type: [{ required: true, message: '请选择标注类型', trigger: 'change' }],
        publish_method: [{ required: true, message: '请选择发布方式', trigger: 'change' }],
        name: [{ validator: checkName, required: true, trigger: ['change', 'blur'] }],
        version: [{ required: true, message: '请输入版本号', trigger: 'blur' }],
        label_format: [{ required: true, message: '请选择标注格式', trigger: 'change' }],
        'ratio.train': [{ validator: checkTrain, required: false, trigger: 'blur' }],
        'ratio.valid': [{ validator: checkValid, required: false, trigger: 'blur' }],
        'ratio.test': [{ validator: checkTest, required: false, trigger: 'blur' }],
      }
    };
  },
  computed: {
    ...get('space/*'),
  },
  watch: {
    annotationDetail: {
      immediate: true,
      handler(data) {
        if (JSON.stringify(data) !== '{}') {
          this.form.data_type = data.data_type;
          this.form.annotation_type = data.annotation_type;
          if (data.annotation_type === 'img_classification') {
            // 图片分类
            this.label_format_show = this.label_format_classification;
          } else {
            // 图片检测
            this.label_format_show = this.label_format;
          }
        }
      },
    }
  },
  methods: {
    show() {
      this.datasetStatus = true;
      this.getDatasetList();
    },
    // 获取数据集列表
    getDatasetList() {
      WorkSpaceService.getDatasetlist({ spaceId: this.space.id }).then((res) => {
        this.datasetList = res.data;
      });
    },
    // 数据类型切换
    dataTypeChange(v) {
      this.form.annotation_type = v === 'text' ? 'text_classification' : 'img_detect';
    },
    // 发布方式切换
    publishTypeChange() {
      this.form.name = '';
      this.form.description = '';
      this.$refs.form.clearValidate(['name', 'version', 'label_format']);
    },
    // 关闭弹层
    closeDialog() {
      this.$refs.form.resetFields();
      this.datasetStatus = !this.datasetStatus;
    },
    // 发布数据集
    createDataset() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return;
        }
        const formData = JSON.parse(JSON.stringify(this.form));
        if (formData.label_format === 'ImageFolder' || (formData.ratio.train == 0 && formData.ratio.valid == 0 && formData.ratio.test == 0)) { // eslint-disable-line
          delete formData.ratio;
        } else {
          formData.ratio.train /= 100;
          formData.ratio.valid /= 100;
          formData.ratio.test /= 100;
        }
        this.submitLaoding = true;
        WorkSpaceService.publishDataset(this.space.id, this.annotationId, formData).then(() => {
          this.$message({
            showClose: true,
            message: '数据集发布成功！',
            type: 'success'
          });
          this.datasetStatus = false;
        }).finally(() => {
          this.submitLaoding = false;
        });
      });
    },
  }
};
</script>
<style lang="scss" scoped>
.pubslish-dataset {
  .el-input,
  .el-textarea {
    width: 280px !important;
  }
  /deep/ .el-select .el-input {
    width: 280px !important;
  }
  /deep/ .el-dialog .el-dialog__body {
    padding: 30px 0px 30px 40px !important;
  }
  /deep/ .form-group-ratio .el-form-item__content:nth-child(2) {
    display: flex;
  }
  /deep/ .el-dialog .el-dialog__body .form-group-ratio .el-form-item__label {
    margin-right: 2px;
  }
  /deep/ .form-group-ratio  .el-input {
    width: 80px !important;
    margin-top: 5px;
  }
  /deep/ .form-group-ratio .el-input-group__append, .el-input-group__prepend {
    padding: 0 5px;
  }
  /deep/ .el-dialog .el-dialog__body .form-group-ratio .el-form-item__error {
    position: absolute;
    left: -90px;
    width: 300px
  }
}
</style>
