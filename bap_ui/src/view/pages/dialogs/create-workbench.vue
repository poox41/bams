<template>
  <el-dialog class="creat_workbench_box" title="配置工作台" :close-on-click-modal="false" width="650px" @close="close" @create="submitForm" @open="open" :visible="showType">
    <div>
      <el-radio-group v-model="radio">
        <section v-for="item in specList" @click="changeRaido(item)" :key="item.id">
          <div class="config">
            <el-radio :label="item.id" :disabled="isDisabled(item)">{{item.name}}</el-radio>
            <p class="tips">{{item.desc}}</p>
            <p class="tips red" v-if="isWarn(item,'cpu') || isWarn(item,'memory') || isWarn(item,'gpu')">剩余配额不足</p>
          </div>
          <div class="indicators">
            <div>
              <p>CPU</p>
              <span :class="{red:isWarn(item,'cpu')}">{{item.cpu}}核</span>
            </div>
            <div>
              <p>内存</p>
              <span :class="{red:isWarn(item,'memory')}">{{item.memory}}G</span>
            </div>
            <div>
              <p>GPU</p>
              <span :class="{red:isWarn(item,'gpu')}">{{item.gpu}}张</span>
            </div>
          </div>
        </section>

      </el-radio-group>
    </div>
    <!-- footer -->
    <span slot="footer" class="dialog-footer">
      <span class="remaining">剩余配额：{{userConf.cpu}} 核，{{userConf.memory}} G，{{userConf.gpu}} GPU</span>
      <span class="remaining">剩余任务：{{userConf.task_count}} 个</span>
      <el-button size="mini" @click="close">
        取 消
      </el-button>
      <el-button size="mini" type="primary" @click="submitForm">
        确 定
      </el-button>
    </span>
  </el-dialog>
</template>

<script>
import AlgorithmService from '@/services/algorithm-new.service';
import { get } from 'vuex-pathify';

export default {
  name: 'CreateWorkbench',

  data() {
    return {
      showType: false,
      radio: '',
      userConf: {
        cpu: 0,
        memory: 0,
        gpu: 0
      },
      specList: []
    };
  },
  computed: {
    ...get('space/*'),
  },
  created() {
    this.getConf();
    this.getSpec();
  },
  methods: {
    changeRaido(item) {
      if (!this.isDisabled(item)) {
        this.radio = item.id;
      }

    },
    isWarn(item, type) {
      return item[type] > this.userConf[type];
    },
    isDisabled(item) {
      return this.isWarn(item, 'cpu') || this.isWarn(item, 'memory') || this.isWarn(item, 'gpu');
    },
    show() {
      this.showType = true;
    },
    open() {
      this.getConf();
      this.getSpec();
    },
    close() {
      this.showType = false;
      this.radio = '';
      this.$emit('close');
    },
    async getConf() {
      const data = await AlgorithmService.getUserConf(this.space.id);
      this.userConf = data.data;
    },
    async getSpec() {
      const data = await AlgorithmService.getSpec();
      this.specList = data.data || [];
    },
    submitForm() {
      if (!this.radio) {
        this.$message({
          showClose: true,
          message: '请选择资源配额',
          type: 'warning'
        });
        return;
      }
      const data = this.specList.find(item => item.id === this.radio);
      this.$emit('create', data);
      this.close();
    },
  },
};
</script>

<style lang="scss">
.creat_workbench_box {
  .el-dialog {
    .el-dialog__body {
      padding: 0;
    }
  }
  .el-radio-group {
    width: 100%;
  }
  section {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 25px 20px;
    box-shadow: 0px 1px 0px 0px rgba(0, 0, 0, 0.08);
    cursor: pointer;
    .config {
      flex: 1;
      margin-right: 40px;
      .el-radio__label {
        font-size: 16px;
        font-weight: 500;
        color: #000000;
      }
      .tips {
        font-size: 14px;
        font-weight: 400;
        color: rgba(0, 0, 0, 0.65);
        margin-top: 15px;
        margin-left: 24px;
      }
      .red {
        color: #f5222d;
      }
    }
    .indicators {
      width: 150px;
      display: flex;
      justify-content: space-between;
      div {
        height: 100%;
        p {
          font-size: 14px;
          font-weight: 400;
          color: rgba(0, 0, 0, 0.45);
          margin-bottom: 15px;
        }
        span {
          font-size: 14px;
          font-weight: 500;
          color: #000000;
        }

        .red {
          color: #f5222d;
        }
      }
    }
  }
  .el-dialog {
    .el-dialog__footer {
      line-height: 28px;
    }
  }
  .remaining {
    float: left;
    font-size: 14px;
    font-weight: 400;
    color: rgba(0, 0, 0, 0.45);
    margin-right: 20px;
  }
}
</style>
