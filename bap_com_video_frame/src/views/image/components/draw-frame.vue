<template>
  <el-drawer custom-class="drawer-window" size="830px" :visible="showType" @close="close" @create="submitForm" @open="open">
    <div class="data-list">
      <div class="data-header">
        <span>{{ $t('engineering.resource') }}</span>
        <span class="close" @click="close">
          <i class="el-icon-close" style="color:#000000"></i>
        </span>
      </div>
      <div class="remaining-box">
        <span class="remaining">{{ $t('engineering.quota') }}{{ userConf.cpu }} {{ $t('engineering.CPU_unit') }}，{{ userConf.memory }} G，{{ userConf.gpu }} {{ $t('engineering.GPU_unit') }} GPU</span>
        <span class="remaining">{{ $t('engineering.tast') }}{{ userConf.task_count }} 个</span>
      </div>
      <el-radio-group v-model="radio">
        <section v-for="item in specList" :key="item.id" class="resource-list" :class="{actived:radio === item.id}" @click="changeRaido(item)">
          <div class="config">
            <el-radio :label="item.id" :disabled="isDisabled(item)">{{ item.name }}</el-radio>
            <p class="tips">{{ item.desc || $t('engineering.noTips') }}</p>
            <p v-if="isWarn(item,'cpu') || isWarn(item,'memory') || isWarn(item,'gpu')" class="tips red">{{ $t('engineering.quotaTips') }}</p>
          </div>
          <div class="indicators">
            <div>
              <p>CPU</p>
              <span :class="{red:isWarn(item,'cpu')}">{{ item.cpu }}{{ $t('engineering.CPU_unit') }}</span>
            </div>
            <div>
              <p>{{ $t('engineering.memory') }}</p>
              <span :class="{red:isWarn(item,'memory')}">{{ item.memory }}G</span>
            </div>
            <div>
              <p>GPU</p>
              <span :class="{red:isWarn(item,'gpu')}">{{ item.gpu }}{{ $t('engineering.GPU_unit') }}</span>
            </div>
          </div>
          <div class="sign">
            <i class="el-icon-check"></i>
          </div>
        </section>

      </el-radio-group>
    </div>
    <!-- footer -->
    <div class="drawer-footer">
      <div>
        <el-button size="mini" @click="close">{{ $t('common.cancel') }}</el-button>
        <el-button size="mini" type="primary" @click="submitForm">
          {{ $t('common.confirm') }}
        </el-button>
      </div>

    </div>
  </el-drawer>
</template>

<script>
import { getUserConf, getSpec } from '@/api/image.service'
import { _localStorage } from '@/plugins/storage'

export default {
  name: 'CreateWorkbench',
  props: {
    defaultResource: {
      type: [String, Number],
      default: ''
    }
  },
  data() {
    return {
      showType: false,
      spaceId: _localStorage.space_id,
      workspaceId: _localStorage.workspace_id,
      radio: '',
      userConf: {
        cpu: 0,
        memory: 0,
        gpu: 0
      },
      specList: []
    }
  },
  created() {
    this.getConf()
    this.getSpec()
  },
  methods: {
    changeRaido(item) {
      if (!this.isDisabled(item)) {
        this.radio = item.id
      }
    },
    isWarn(item, type) {
      return item[type] > this.userConf[type]
    },
    isDisabled(item) {
      return this.isWarn(item, 'cpu') || this.isWarn(item, 'memory') || this.isWarn(item, 'gpu')
    },
    show() {
      this.showType = true
    },
    open() {
      this.radio = this.defaultResource
      this.getConf()
      this.getSpec()
    },
    close() {
      this.showType = false
      this.radio = ''
      this.$emit('close')
    },
    async getConf() {
      const data = await getUserConf(this.spaceId)
      this.userConf = data.data.data
    },
    async getSpec() {
      const data = await getSpec()
      this.specList = data.data.data || []
    },
    submitForm() {
      if (!this.radio) {
        this.$message({
          showClose: true,
          message: this.$t('engineering.resourceTips'),
          type: 'warning'
        })
        return
      }
      const data = this.specList.find(item => item.id === this.radio)
      this.$emit('toConfirmDrawFrame', data)
      this.close()
    }
  }
}
</script>

<style lang="scss">
.drawer-window {
  .el-drawer__header {
    display: none;
  }
  .el-radio-group {
    width: 100%;
    display: flex;
    flex-wrap: wrap;
    padding: 0 24px 16px;
  }
  .resource-list {
    position: relative;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 24px 16px;
    // box-shadow: 0px 1px 0px 0px rgba(0, 0, 0, 0.08);
    cursor: pointer;
    width: 335px;
    background: #FFFFFF;
    border-radius: 4px;
    border: 1px solid #E2E2E2;
    margin-right: 15px;
    margin-bottom:16px;
    font-weight: 400;
    .el-radio__label {
      padding-left:0;
      font-size: 14px;
      color: #1D2129;
    }
     .el-radio__input  {
      display: none;
    }

    .config {
      flex: 1;
      margin-right: 40px;
      .el-radio__label {
        font-size: 14px;
        font-weight: 500;
        color: #000000;
      }
      .tips {
        font-size: 12px;
        font-weight: 400;
        color: #999;
        margin-top: 15px;
        line-height: 16px;
        margin-bottom:0;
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
          margin-top:0;
          margin-bottom: 15px;
        }
        span {
          font-size: 14px;
          font-weight: 500;
          color: #1D2129;
        }

        .red {
          color: #f5222d;
        }
      }
    }
  }
  .actived {
    background: rgba(24,176,115,0.05);
    border: 1px solid #18B073;
    .sign {
      width: 0;
      height: 0;
      border-left: 16px solid transparent;
      border-right: 0px solid transparent;
      border-bottom: 16px solid #18B073;
      position: absolute;
      bottom:0;
      right:0;
      i {
        color:#fff;
        font-size:10px;
        position: absolute;
        left:-10px;
        top:6px;
        font-weight: bold;
      }
    }
  }
  .remaining-box {
    padding:0 24px;
    line-height: 50px;
  }
  .remaining {
    float: left;
    font-weight: 400;
    font-size: 12px;
    color: #666666;
    margin-right: 20px;
  }
  .data-list {
    flex:1;
    // background: #F5F7FA;
    .data-header {
      height:56px;
      line-height: 56px;
      background: #fff;
      display: flex;
      justify-content: space-between;
      padding:0 16px;
      border-bottom:1px solid #DADADA;
      span:first-child {
        font-weight: 500;
        font-size: 16px;
        color: rgba(0,0,0,0.9);
      }
      .close {
        cursor: pointer;
      }
    }
    .card-content {
      display: flex;
      flex-wrap: wrap;
      padding:24px;
      height:480px;
      overflow-y: auto;
      align-content: baseline;
      .el-checkbox {
        left:14px;
        top:14px;
      }
      /deep/ .el-checkbox__label {
        display: none;
      }
      /deep/ .el-checkbox__input.is-disabled .el-checkbox__inner {
        cursor: pointer;
        background-color:#fff;
      }
      /deep/ .el-checkbox__input.is-disabled.is-checked .el-checkbox__inner {
        background-color: #18B073;
        border-color: #18B073;
        &::after {
          border-color:#fff;
        }
      }
      .box-card {
        width: 306px;
        height:177px;
        margin:0 8px 8px 0;
        box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
        border-radius: 3px;
        position: relative;
        cursor: pointer;
        .card-bg {
          height:128px;
          width:100%;
          background:#C8CFDB;
          border-top-right-radius: 4px;
          border-top-left-radius: 4px;
        }

        .card-name {
          height:32px;
          background:rgba(0, 0, 0, 0.5);
          color:#fff;
          line-height: 32px;
          padding:0 10px;
          font-size:14px;
          width:286px;
          position: absolute;
          bottom:49px;
        }
        .bottom-box {
          display: flex;
          justify-content: space-between;
          align-items: center;
          height:49px;
          background:#F5F7FA;
          padding:0 10px;
          border-bottom-right-radius: 4px;
          border-bottom-left-radius: 4px;

          .user {
            display: flex;
            align-items: center;

            .avatar {
              width: 24px;
              height: 24px;
              border-radius: 50%;
              text-align: center;
            }

          }

          span {
            font-weight: 400;
            font-size: 14px;
            color: #333333;
            margin-left: 9px;
          }
        }
      }
    }
    .pagination {
      text-align: right;
    }
  }
  .drawer-footer {
    position: absolute;
    bottom:10px;
    border-top:1px solid #E2E2E2;
    width:830px;
    text-align: right;
    div {
      margin-top:10px;
      margin-right:24px;
    }
  }
}
</style>
