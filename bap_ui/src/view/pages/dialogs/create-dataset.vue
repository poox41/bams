<template>
  <el-dialog
    class="creat_dataset_box"
    :close-on-click-modal="false"
    :title="editTypeName"
    width="580px"
    @close="closeDialog"
    :visible="creDatVisible"
    @open="open"
  >
    <!-- content -->
    <el-form
      :model="form"
      :rules="rules"
      label-width="100px"
      ref="form"
      @submit.native.prevent
    >
      <el-form-item label="数据集名称" prop="name">
        <el-input
          v-model="form.name"
          :disabled="!!datasetName"
          maxlength="45"
          auto-complete="off"
          size="small"
          placeholder="请输入数据集名称"
        >
        </el-input>
      </el-form-item>
      <el-form-item label="版本" prop="version">
        <el-input
          v-model="form.version"
          maxlength="45"
          auto-complete="off"
          size="small"
          placeholder="请输入数据集版本"
        >
        </el-input>
      </el-form-item>
      <el-form-item label="数据目录" prop="dataset_file_path">
        <SelectTree ref="selectTree" :datas="dirList" @setData="setData" />
      </el-form-item>
      <el-form-item label="数据类型" prop="data_type">
        <el-radio-group v-model="form.data_type" @change="dataTypeChange">
          <el-radio label="text">文本</el-radio>
          <el-radio label="image">图片</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="标注类型" prop="annotation_type">
        <el-radio-group
          v-model="form.annotation_type"
          v-if="form.data_type === 'image'"
          @change="annotationTypeChange"
        >
          <el-radio label="img_detect">图片检测</el-radio>
          <el-radio label="img_classification">图片分类</el-radio>
          <el-radio label="text_detect">文本检测</el-radio>
        </el-radio-group>
        <el-radio-group v-model="form.annotation_type" v-else>
          <el-radio label="text_classification">文本分类</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="标注格式" prop="label_format">
        <el-select
          size="small"
          v-model="form.label_format"
          placeholder="请选择标注格式"
        >
          <el-option
            v-for="(item, index) in setLabelFormat"
            :key="index"
            :label="item.name"
            :value="item.type"
          >
          </el-option>
        </el-select>
      </el-form-item>
      <el-form-item label="备注" prop="description">
        <el-input
          v-model="form.description"
          maxlength="512"
          type="textarea"
          resize="none"
          auto-complete="off"
          size="small"
          placeholder="请输入备注"
        >
        </el-input>
      </el-form-item>
    </el-form>

    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button size="mini" type="primary" @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from "vuex-pathify";
import { cloneDeep } from "lodash";
import DatasetService from "@/services/dataset.service";
import SelectTree from "../dataset/components/selectTree.vue";

export default {
  name: "CreateDataset",
  components: { SelectTree },
  props: {
    creDatVisible: { type: Boolean, default: false },
    editType: { type: String, default: "create" },
    dataset: { type: Object, default: () => [{}] },
    datasetName: { type: String, default: () => "" },
  },

  data() {
    return {
      baseUrl: "",
      form: {
        name: "",
        version: "v1",
        data_type: "text",
        annotation_type: "text_classification",
        dataset_file_path: "",
        dataset_type: "train",
        label_format: "",
        description: "",
      },
      label_format: [
        { name: "YOLOv5 txt格式", type: "YOLOv5 txt" },
        { name: "COCO json格式", type: "COCO json" },
        { name: "VOC xml格式", type: "VOC xml" },
        { name: "VOC2017 txt格式", type: "VOC2017 txt" },
        { name: "其他", type: "other" },
      ],
      // 图片分类标注格式
      label_format_classification: [
        { name: "ImageFolder格式", type: "ImageFolder" },
        { name: "其他", type: "other" },
      ],
      rules: {
        name: [
          { required: true, message: "请输入数据集名称", trigger: "blur" },
          {
            pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/,
            message: "名称只能由中英文(可大小写)、数字、. _ - 组成",
          },
        ],
        dataset_file_path: [
          { required: true, message: "请选择数据目录", trigger: "change" },
        ],
        version: {
          required: true,
          message: "请输入数据集版本",
          trigger: "blur",
        },
        label_format: {
          required: true,
          message: "请选择标注格式",
          trigger: "change",
        },
      },
      addrTips: "",
      dirList: [{}],
    };
  },

  computed: {
    ...get("space/*"),
    editTypeName() {
      return this.editType === "create" ? "创建数据集" : "创建数据集版本";
    },
    setLabelFormat() {
      // 图片分类
      if (this.form.annotation_type === "img_classification") {
        return this.label_format_classification;
      }
      if (this.form.annotation_type === "text_detect") {
        return this.label_format.filter(i => i.type !== "other");
      }
      return this.form.annotation_type !== "img_detect"
        ? this.label_format.filter(i => i.type === "other")
        : this.label_format;
    },
  },

  async mounted() {
    // this.baseUrl = `/nfs/dap/data/${this.space.name}/`;
    const dirList = await DatasetService.getDir(this.space.id);
    this.dirList = dirList.data;
  },

  methods: {
    open() {
      this.form.name = this.datasetName;
    },
    closeDialog() {
      this.form.name = "";
      this.form.label_format = "";
      this.resetForm();
      this.$emit("closeDialog");
    },
    setData(v) {
      this.form.dataset_file_path = v;
    },
    dataTypeChange(v) {
      this.form.annotation_type = v === "text" ? "text_classification" : "img_detect";
      this.form.label_format = "";
    },
    annotationTypeChange() {
      this.form.label_format = "";
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          // 判断用户进行的是增加操作还是删除操作
          const dataset = cloneDeep(this.form);
          // dataset.dataset_file_path = this.$refs.selectTree.val;
          // if (this.editType === 'create') {
          const message = this.editType === "create"
              ? "数据集创建成功"
              : "数据集版本创建成功";
          this.$emit("createDat", { dataset, message });
          // } else {
          //   this.$emit('editDat', dataset, this.dataset.id);
          // }
          return true;
        }
        return false;
      });
    },
    resetForm() {
      this.$refs.selectTree.reset();
      this.$refs.form.resetFields();
    },

    // 提示搜索框所用方法
    querySearch(queryString, cb) {
      const list = this.serverAddressList;
      const results = queryString
        ? list.filter(this.createFilter(queryString))
        : list;
      // 调用 callback 返回建议列表的数据
      cb(results);
    },
    createFilter(queryString) {
      return list => (
          list.value.toLowerCase().indexOf(queryString.toLowerCase()) === 0
        );
},
    // filter dataset address
    filterAddress(addrs) {
      const arr = [];
      // 后端返回Array形式，要清洗成这个饿了么组件需要的数据格式。
      addrs.forEach((element) => {
        const item = { value: element }; // eslint-disable-line
        arr.push(item);
      });
      return arr;
    },
  },
};
</script>

<style lang="scss">
.tooltip {
  margin-left: 15px !important;
}
.creat_dataset_box {
  .el-input,
  .el-select,
  .el-textarea {
    width: 280px !important;
  }
}
</style>
