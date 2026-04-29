<!--
 * @Description: 批量增强选择组件
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-10 13:52:49
 * @LastEditors: lym
 * @LastEditTime: 2024-08-23 15:43:40
-->
<template>
  <el-dialog class="batch-enhance" :title="$t('common.batchEnhance')" :close-on-click-modal="false" width="700px" :visible="true" @close="closeDialog">
    <!-- content -->
    <el-steps :active="activeStep" finish-status="success" simple>
      <el-step :title="$t('common.chooseRange')"></el-step>
      <el-step :title="$t('common.resourceConf')"></el-step>
    </el-steps>
    <div v-if="activeStep === 1" class="form-step-one">
      <el-form ref="form" :model="form" label-width="100px" :rules="rules" @submit.native.prevent>
        <el-form-item key="filterType" :label="$t('common.filter')" prop="filterType">
          <el-select v-model="form.filterType" size="small" @change="changeFilter">
            <el-option v-for="(item, index) in allList" :key="index" :label="item.name" :value="item.type">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('common.range')" class="form-range" prop="begin_index">
          <span class="form-range-start">从</span>
          <el-form-item class="long_select">
            <el-input-number v-model="form.begin_index" :placeholder="$t('common.begin')" :min="1" :max="totalCount" :precision="0" size="small" controls-position="right"></el-input-number><span class="form-range-end">{{ $t('common.to') }}</span>
          </el-form-item>
          <!-- 版本选择 -->
          <el-form-item class="short_select" prop="end_index">
            <el-input-number v-model="form.end_index" :placeholder="$t('common.finish')" :precision="0" :min="1" :max="totalCount" size="small" controls-position="right"></el-input-number>
          </el-form-item>
        </el-form-item>
      </el-form>
    </div>
    <div v-if="activeStep === 2" class="form-step-two">
      <el-radio-group v-model="radio" class="step-two-content">
        <section v-for="item in specList" :key="item.id" @click="changeRaido(item)">
          <div class="config">
            <el-radio :label="item.id" :disabled="isDisabled(item)">{{ item.name }}</el-radio>
            <p class="tips">{{ item.desc }}</p>
            <p v-if="isWarn(item,'cpu') || isWarn(item,'memory') || isWarn(item,'gpu')" class="tips red">{{ $t('common.quotaTips') }}</p>
          </div>
          <div class="indicators">
            <div>
              <p>CPU</p>
              <span :class="{red:isWarn(item,'cpu')}">{{ item.cpu }}{{ $t('common.CPU_unit') }}</span>
            </div>
            <div>
              <p>{{ $t('common.memory') }}</p>
              <span :class="{red:isWarn(item,'memory')}">{{ item.memory }}G</span>
            </div>
            <div>
              <p>GPU</p>
              <span :class="{red:isWarn(item,'gpu')}">{{ item.gpu }}{{ $t('common.GPU_unit') }}</span>
            </div>
          </div>
        </section>
      </el-radio-group>
    </div>
    <!-- footer -->
    <div v-if="activeStep === 1" slot="footer">
      <el-button size="mini" @click="closeDialog">{{ $t('common.cancel1') }}</el-button>
      <el-button size="mini" type="primary" @click="nextStep">{{ $t('common.nextStep') }}</el-button>
    </div>
    <!-- footer -->
    <div v-if="activeStep === 2" slot="footer" class="dialog-footer">
      <div class="footer-config">
        <span class="remaining">{{ $t('common.quota') }}{{ userConf.cpu }} {{ $t('common.CPU_unit') }}，{{ userConf.memory }} G，{{ userConf.gpu }} GPU</span>
        <span>{{ $t('common.tast') }}{{ userConf.task_count }} {{ $t('common.piece') }}</span>
      </div>
      <div class="footer-btn">
        <el-button size="mini" @click="closeDialog">{{ $t('common.cancel1') }}</el-button>
        <el-button size="mini" type="primary" @click="preStep">{{ $t('common.lastStep') }}</el-button>
        <el-button size="mini" type="primary" :loading="submitLaoding" @click="submitForm">{{ $t('common.confirm') }}</el-button>
      </div>
    </div>
  </el-dialog>
</template>

<script>
import { getUserConf, getSpec } from '@/api/image.service'
import { _localStorage } from '@/plugins/storage'
import { createEnhanceTask } from '@/api/image.service'
export default {
  name: 'BatchEnhance',
  props: {
    editType: { type: String, default: 'create' },
    enhancedParameters: { type: Object, default: () => {} },
    totalCount: { type: Number, default: 0 }
  },
  data() {
    const endValidator = (rule, value, callback) => {
      if (!value) {
        return callback(new Error(this.$t('common.imgTip')))
      } else if (Number(value) < Number(this.form.begin_index)) {
        return callback(new Error(this.$t('common.imgTip1')))
      } else {
        callback()
      }
    }
    return {
      submitLaoding: false,
      activeStep: 1, // 当前的执行步骤
      form: {
        filterType: 'self'
      },
      spaceId: _localStorage.space_id,
      workspaceId: _localStorage.workspace_id,
      rules: {
        begin_index: [{
          required: true,
          message: this.$t('common.imgTip2'),
          trigger: 'blur'
        }],
        end_index: [{
          required: true,
          trigger: 'blur',
          validator: endValidator
        }]
      },
      radio: '',
      userConf: {
        cpu: 0,
        memory: 0,
        gpu: 0
      },
      specList: []
    }
  },
  computed: {
    allList() {
      return [
        { name: this.$t('common.self'), type: 'self' },
        { name: this.$t('common.all'), type: 'all' }
      ]
    }
  },
  created () {
    this.getConf()
    this.getSpec()
  },
  methods: {
    // 范围选择
    changeFilter() {
      if (this.form.filterType === 'all') {
        this.form.begin_index = 1
        this.form.end_index = this.totalCount
      }
    },
    getConf() {
      getUserConf(this.spaceId).then((res) => {
        this.userConf = res.data.data
      })
    },
    getSpec() {
      getSpec().then((res) => {
        this.specList = res.data.data || []
      })
    },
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
    // 关闭
    closeDialog() {
      this.$emit('closeDialog', false)
    },
    preStep() {
      this.activeStep = 1
    },
    // 下一步
    nextStep() {
      this.$refs.form.validate((valid) => {
        if (!valid) {
          return
        }
        this.activeStep = 2
      })
    },
    // 提交
    submitForm() {
      if (!this.radio) {
        this.$message({
          message: this.$t('common.noResource'),
          type: 'error'
        })
        return
      }
      const container_resource_json = this.specList.find(item => item.id === this.radio)
      const params = {
        data_workspace_id: this.workspaceId,
        begin_index: this.form.begin_index,
        end_index: this.form.end_index,
        enhanced_parameters: this.enhancedParameters,
        container_resource_json
      }
      createEnhanceTask(this.spaceId, params).then((res) => {
        this.closeDialog()
      })
    }
  }
}
</script>

<style lang="scss" scoped>
.batch-enhance {
  /deep/ .el-dialog .el-dialog__body {
    padding: 0 0 20px 0!important;
  }
  /deep/ .el-select {
    width: 320px;
  }
  .el-steps--simple {
    font-size: 14px;
    background-color: #fff !important;
    border-bottom: 1px solid #eee;
    padding: 10px 94px;
  }
  /deep/ .el-step .el-step__title {
    font-size: 14px !important;
  }
  .form-step-one {
    padding: 20px 0px 0 42px;
  }
  /deep/ .form-range .el-form-item__content:nth-child(2) {
    display: flex;
  }
  /deep/ .el-step__title.is-success {
    color: #1890FF !important;
  }
  /deep/ .el-step__head.is-success {
    color: #1890FF !important;
    border-color: #1890FF !important;
  }
  .form-range-start {
    margin-right: 10px;
  }
  .form-range-end {
    margin: 0 10px;
  }
  .dialog-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .footer-btn {
    width: 280px;
  }
  .footer-config {
    word-break: break-all;
    text-align: left;
    font-size: 14px;
    font-weight: 400;
    color: rgba(0, 0, 0, 0.45);
    .remaining {
      margin-right: 10px;
    }
  }
  .form-step-two {
    width: 100%;
    height: 500px;
    overflow: hidden;
  }
  .step-two-content {
    width: 100%;
    height: 100%;
    overflow-y: auto;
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
}
</style>
