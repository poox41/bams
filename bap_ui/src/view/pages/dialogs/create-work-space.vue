<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-01-10 14:30:27
 * @LastEditors: Tentel
 * @LastEditTime: 2022-09-27 14:45:39
-->
<template>
  <el-dialog
    class="creat_dataset_box"
    :close-on-click-modal="false"
    title="创建工作区"
    width="550px"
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
      <el-form-item label="名称" prop="name">
        <el-input
          v-model="form.name"
          maxlength="45"
          auto-complete="off"
          size="small"
          placeholder="请输入工作区名称"
        >
        </el-input>
      </el-form-item>
      <el-form-item label="数据源类型">
        <el-select
          v-model="form.data_source_type"
          placeholder=""
          prop="data_source_type"
          size="small"
        >
          <el-option label="数据目录" value="directory"></el-option>
          <el-option label="数据服务API" value="api"></el-option>
        </el-select>
      </el-form-item>
      <el-form-item
        label="数据目录"
        prop="source_path"
        v-if="form.data_source_type === 'directory'"
      >
        <SelectTree ref="selectTree" :datas="dirList" @setData="setData" />
      </el-form-item>
      <el-form-item
        label="Path"
        prop="path"
        v-if="form.data_source_type === 'api'"
      >
        <el-input
          v-model="form.path"
          size="small"
          placeholder="请输入path"
          @blur="pathBlur"
        >
        </el-input>
      </el-form-item>
      <el-form-item
        label="Query"
        prop="query"
        v-if="form.data_source_type === 'api'"
      >
        <el-table
          border
          :data="tableData"
          style="width: 80%"
          class="form-table"
        >
          <!-- <el-table-column prop="key" label="key"> </el-table-column> -->
          <el-table-column label="key" prop="key">
            <template slot-scope="scope">
              <el-input
                size="mini"
                v-model="tableData[scope.$index].key"
              ></el-input>
            </template>
          </el-table-column>
          <el-table-column label="value" prop="value">
            <template slot-scope="scope">
              <el-input
                size="mini"
                v-model="tableData[scope.$index].value"
              ></el-input>
            </template>
          </el-table-column>
        </el-table>
        <div class="add-wrapper">
          <i class="el-icon-plus" @click="addQuery"></i>
        </div>
        <div class="http-wrapper">
          <el-button
            @click="testApi"
            size="mini"
            type="primary"
            :loading="loading"
            >发起请求</el-button
          >
        </div>
      </el-form-item>
      <el-form-item
        label="返回值"
        prop="desc"
        v-if="form.data_source_type === 'api'"
      >
        <el-input type="textarea" rows="5" v-model="form.desc"></el-input>
        <div :class="['tips', { error: errorVerfication }]" v-if="isHttped">
          <span
            >校验{{ errorVerfication ? "失败" : "成功" }} 数据量预估：{{
              count
            }}</span
          >
        </div>
      </el-form-item>
    </el-form>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="closeDialog">取 消</el-button>
      <el-button
        size="mini"
        type="primary"
        @click="submitForm"
        :disabled="connotCommit"
      >
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from "vuex-pathify";
import { cloneDeep, forIn } from "lodash";
import DatasetService from "@/services/dataset.service";
import SelectTree from "../dataset/components/selectTree.vue";
import WorkSpaceService from "@/services/work-space.service";

export default {
  name: "CreateWorkSpace",
  components: { SelectTree },
  props: {
    creDatVisible: { type: Boolean, default: false },
  },

  data() {
    return {
      baseUrl: "",
      dirList: [{}],
      form: {
        name: "",
        data_source_type: "api",
        source_path: "",
        path: "",
        desc: "",
      },
      rules: {
        name: [
          { required: true, message: "请输入工作区名称", trigger: "blur" },
          {
            pattern: /^[\u4e00-\u9fa5_a-zA-Z0-9.-]+$/,
            message: "名称只能由中英文(可大小写)、数字、. _ - 组成",
          },
        ],
        source_path: [
          { required: true, message: "请选择数据目录", trigger: "change" },
        ],
        path: [
          { required: true, message: "请输入path", trigger: "change" },
          {
            validator: this.validateUrl,
            trigger: ["blur", "change"],
          },
        ],
      },
      tableData: [],
      count: 0,
      isHttped: false,
      errorVerfication: false,
      loading: false,
    };
  },

  computed: {
    ...get("space/*"),
    connotCommit() {
      return (
        (this.form.data_source_type === "api"
        && !this.isHttped) || this.errorVerfication
      );
    },
  },

  async mounted() {
    // this.baseUrl = `/nfs/dap/data/${this.space.name}/`;
    const dirList = await DatasetService.getDir(this.space.id);
    this.dirList = dirList.data;
  },
  watch: {
    tableData: {
      handler(val) {
        const urls = this.form.path.split("?");
        if (!urls[0] || val.length < 1) return;
        let str = "?";
        val.forEach((item, index) => {
          str
            += index > 0
              ? `&${item.key}=${item.value}`
              : `${item.key}=${item.value}`;
        });
        this.form.path = urls[0] + str;
      },
      deep: true,
      immediate: true,
    },
  },

  methods: {
    validateUrl(rule, value, callback) {
      console.log(value);
      const reg = /^(https?:\/\/)([0-9a-z.]+)(:[0-9]+)?([/0-9a-z.]+)?(\?[0-9a-z&=]+)?(#[0-9-a-z]+)?/i;
      if (value) {
        if (!reg.test(value)) {
          callback(new Error("请输入正确的path"));
        }
      }
      callback();
    },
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
      this.form.source_path = v;
    },
    addQuery() {
      this.tableData.push({ key: "", value: "" });
    },
    testApi() {
      const urlArr = this.form.path.split("?");
      const api = urlArr.join("&");
      this.loading = true;
      this.errorVerfication = false;
      this.isHttped = false;
      this.form.desc = '';
      WorkSpaceService.testApi(api)
        .then((res) => {
          if (res.data.http_status !== 200) {
            this.$message({
              showClose: true,
              message: "请求失败",
              type: "error",
            });
            return;
          }
          this.isHttped = true;
          this.count = res.data.result.count;
          this.form.desc = JSON.stringify(res.data.result.data);
          this.verificationFormat(res.data.result.data);
        })
        .catch(() => {
          this.count = 0;
        })
        .finally(() => {
          this.loading = false;
        });
    },
    verificationFormat(arr) {
      arr.forEach((item) => {
        const keys = Object.keys(item);
        if (keys.includes("annotation_info")) {
          console.log(item.annotation_info);
        } else {
          this.errorVerfication = true;
        }
        if (keys.includes("size")) {
          const sizeKeys = Object.keys(item.size);
          if (!sizeKeys.includes("height") || !sizeKeys.includes("width")) {
            this.errorVerfication = true;
          }
        } else {
          this.errorVerfication = true;
        }
      });
    },
    // keyChange() {
    //   const url = this.form.path.split("?")[0];
    //   let str = "?";
    //   this.tableData.forEach((item, index) => {
    //     str
    //       += index > 0
    //         ? `&${item.key}=${item.value}`
    //         : `${item.key}=${item.value}`;
    //   });
    //   this.form.path = url + str;
    // },
    pathBlur(e) {
      const { value } = e.target;
      const reg = /^(https?:\/\/)([0-9a-z.]+)(:[0-9]+)?([/0-9a-z.]+)?(\?[0-9a-z&=]+)?(#[0-9-a-z]+)?/i;
      const result = reg.test(value);
      if (result) {
        this.parseURLParams(value);
      }
    },
    parseURLParams(url) {
      const queryParams = {};
      // 正则匹配规则
      const reg = /([^?=&]+)=([^?=&]+)/g;
      // 利用replace替换
      url.replace(reg, (...args) => {
        // 用伪数组进行键值对拼接
        // queryParams[args[1]] = args[2];
        [, , queryParams[args[1]]] = args;
      });
      console.log(121212, queryParams);
      // 返回参数键值对
      this.createTableData(queryParams);
      // return queryParams;
    },
    createTableData(obj) {
      const arr = [];
      Object.keys(obj).forEach((key) => {
        console.log(key);
        arr.push({
          key,
          value: obj[key],
        });
      });
      this.tableData = arr;
    },
    submitForm() {
      this.$refs.form.validate((valid) => {
        if (valid) {
          if (this.form.data_source_type === "api") {
            this.form.source_path = this.form.path;
          }
          const dataset = cloneDeep(this.form);
          delete dataset.path;
          this.$emit("createDat", dataset);
          return true;
        }
        return false;
      });
    },
    resetForm() {
      this.isHttped = false;
      this.errorVerfication = false;
      this.count = null;
      this.tableData = [];
      this.$refs.selectTree && this.$refs.selectTree.reset();
      this.$refs.form.resetFields();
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
<style lang="scss" scoped>
.add-wrapper {
  width: 80%;
  display: flex;
  justify-content: flex-end;
  align-items: end;
  flex-direction: column;
  box-sizing: border-box;
  border: 1px solid #ebeef5;
  border-top: none;
  margin-left: 35px;
  padding: 10px 10px 10px 0;
  .el-button {
    margin-top: 10px;
  }
}
.http-wrapper {
  width: 100%;
  display: flex;
  justify-content: flex-end;
  padding-right: 35px;
  box-sizing: border-box;
  padding-top: 15px;
}
.form-table {
  .el-input {
    width: 100% !important;
  }
}
.tips {
  padding-left: 33px;
  color: #18b073;
  &.error {
    color: #f56c6c;
  }
}
</style>
