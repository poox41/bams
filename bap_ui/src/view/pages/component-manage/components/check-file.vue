<!--
 * @desc: 新建资源配置
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-02-11 15:26:04
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-07 11:38:12
-->
<template>
  <el-dialog class="check-file" :close-on-click-modal="false" title="代码预览" width="800px" @open="init" @close="closeDialog" :visible="showFile" append-to-body>
    <header>{{file_info.file_info && file_info.file_info.name}}</header>
    <!-- content -->
    <div class="content">
      <section>
        <div class="title">组件模板</div>
        <codemirror :value="value" :options="options" />
      </section>

      <section>
        <div class="title">输入 / 输出参数类型说明</div>
        <el-table :data="tips" style="width: 100%">
          <el-table-column prop="type" label="参数类型" width="180">
          </el-table-column>
          <el-table-column prop="desc" label="描述">
          </el-table-column>
        </el-table>
      </section>

      <section>
        <div class="title">输入参数校验结果</div>
        <el-table :data="file_info.input_params" style="width: 100%">
          <el-table-column prop="name" label="参数名" width="180">
          </el-table-column>
          <el-table-column prop="type" label="参数类型" width="180">
          </el-table-column>
          <el-table-column prop="default" label="默认值" width="180">
          </el-table-column>
        </el-table>
      </section>

      <section>
        <div class="title">输出参数校验结果</div>
        <el-table :data="file_info.output_params" style="width: 100%">
          <el-table-column prop="name" label="参数名" width="180">
          </el-table-column>
          <el-table-column prop="type" label="参数类型" width="180">
          </el-table-column>
          <el-table-column prop="default" label="默认值" width="180">
          </el-table-column>
        </el-table>
      </section>

      <section>
        <div class="title">运行参数校验结果</div>
        <el-table :data="file_info.run_params" style="width: 100%">
          <el-table-column prop="name" label="参数名" width="180">
          </el-table-column>
          <el-table-column prop="type" label="参数类型" width="180">
          </el-table-column>
          <el-table-column prop="default" label="默认值" width="180">
          </el-table-column>
        </el-table>
      </section>
    </div>

    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" type="primary" @click="closeDialog">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import { get } from 'vuex-pathify';
import ComponentsManagement from '@/services/components-management.service';
import { codemirror } from 'vue-codemirror';
// import 'codemirror/theme/base16-dark.css'; // eslint-disable-line

import "codemirror/mode/python/python.js"; // eslint-disable-line

export default {
  name: 'CreateResource',
  props: {
    editType: { type: String, default: 'create' },
    file_info: { type: Object }
  },
  components: {
    codemirror
  },
  data() {
    return {
      typeName: '新建',
      submitLaoding: false,
      showFile: false,
      value: '',
      options: {
        mode: 'python',
        // theme: 'base16-dark',
        readOnly: 'nocursor',
        // 缩进格式
        tabSize: 2,
      },
      tips: [{
        type: 'Dataset',
        desc: '数据集，参数的field是一个select，则需要调用数据集下拉接口',
      }, {
        type: 'Net',
        desc: '模型网络',
      }, {
        type: ' Model',
        desc: '模型文件',
      }, {
        type: 'String',
        desc: '字符串',
      }, {
        type: 'Int',
        desc: '整型',
      }, {
        type: 'Float',
        desc: '浮点',
      }],
      argus: []
    };
  },
  created() {
    this.typeName = this.editType === 'create' ? '新建' : '编辑';
  },
  computed: {
    ...get('space/*'),
  },
  methods: {
    show() {
      this.showFile = true;
    },
    async init() {
      const data = await ComponentsManagement.preview(this.space.id, this.file_info.file_id);
      this.value = data.data.file_content;
    },
    checkBlob(file) {
      console.log(file);
    },
    // 关闭
    closeDialog() {
      this.showFile = false;
    },

  }
};
</script>

<style lang="scss" scoped>
.check-file {
  .vue-codemirror {
    border: 1px solid rgba(0, 0, 0, 0.15);
  }
  header {
    font-size: 18px;
    color: rgba(0, 0, 0, 0.85);
    padding: 20px 0;
    border-bottom: 1px solid rgba(0, 0, 0, 0.15);
    padding-left: 30px;
  }
  .content {
    padding: 30px 60px 30px 40px;
  }
  section {
    margin-bottom: 30px;
    .title {
      font-size: 18px;
      color: rgba(0, 0, 0, 0.85);
      margin-bottom: 10px;
    }
  }
  /deep/ .el-dialog__body {
    padding: 0;
    max-height: 700px;
  }
}
</style>

