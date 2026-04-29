<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-02-11 15:41:35
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-24 15:07:08
-->
<template>
  <div class="box">
    <el-form ref="orderForm" :disabled="disabled" label-position="top" :model="orderFormData" :validate-on-rule-change="false" label-width="90px" @submit.native.prevent>
      <el-form-item label="组件名称">
        <span class="text_span">{{ orderFormData.name }}</span>
        <!-- <el-input v-model="orderFormData.name" placeholder="请输入标题" @input="debounceHandler" @keyup.native.enter="debounceHandler"></el-input> -->
      </el-form-item>
      <el-form-item label="组件编号">
        <span class="text_span">{{ orderFormData.no }}</span>
      </el-form-item>
      <el-form-item label="组件说明">
        <span class="text_span">{{ orderFormData.description }}</span>
        <!-- <el-input v-model="orderFormData.description" :autosize="{ minRows: 3, maxRows: 4 }" type="textarea" placeholder="请输入描述" @input="debounceHandler" @keyup.native.enter="debounceHandler"></el-input> -->
      </el-form-item>
      <el-form-item v-if="orderFormData.input_params.length" label="输入连接桩">
        <div v-for="item in orderFormData.input_params" :key="item.id" class="port">
          <div class="names">
            <span>{{ item.name }}</span>
            <el-tooltip effect="dark" :content="item.help" placement="top">
              <i class="iconfont icon-Info"></i>
            </el-tooltip>
          </div>
          <div class="link">
            <span class="link_status" :class="{isLink:isLink(item.id) }">{{ isLink(item.id) ? '已连接' : '未连接' }}</span>
            <span class="link_type"><i class="iconfont icon-Tag"></i>{{ item.type }}</span>
          </div>
        </div>
      </el-form-item>
      <el-form-item v-if="orderFormData.output_params.length" label="输出连接桩">
        <div v-for="item in orderFormData.output_params" :key="item.id" class="port">
          <div class="names">
            <span>{{ item.name }}</span>
            <el-tooltip effect="dark" :content="item.help" placement="top">
              <i class="iconfont icon-Info"></i>
            </el-tooltip>
          </div>
          <div class="link">
            <span class="link_status" :class="{isLink:isLink(item.id) }">{{ isLink(item.id) ? '已连接' : '未连接' }}</span>
            <span class="link_type"><i class="iconfont icon-Tag"></i>{{ item.type }}</span>
          </div>
        </div>
      </el-form-item>
      <p v-if="orderFormData.run_params.length" class="run_params">运行参数</p>
      <el-form-item v-for="(item,index) in orderFormData.run_params" :key="index" :prop="item.name" :rules="{ required: item.required, validator: validatePass, trigger: 'change' }">
        <!-- <div class="run_params"> -->
        <template slot="label">
          <p class="title">{{ item.name }}
            <el-tooltip effect="dark" :content="item.help" placement="top">
              <i class="iconfont icon-Info"></i>
            </el-tooltip>
          </p>
          <span class="link_type"><i class="iconfont icon-Tag"></i>{{ item.type }}</span>
        </template>

        <el-input v-if="item.field === 'input'" v-model="item.value" maxlength="45" size="small" placeholder="请输入"></el-input>
        <!-- <el-cascader v-else :ref="`cascader_${index}`" v-model="val" :popper-append-to-body=" true" clearable :props="props" placeholder="请选择数据集" @change="(v)=>checkDataSet(v,item)"></el-cascader> -->
        <div v-else class="form-group-dataset">
          <el-form-item class="long_select">
            <el-select v-model="item.value.name" size="small" filterable placeholder="请选择数据集" @change="(v)=>selectDataset(v,item)">
              <el-option v-for="(item1) in datasetList" :key="item1.name" :label="item1.name" :value="item1.name">
              </el-option>
            </el-select>
          </el-form-item>
          <!-- 版本选择 -->
          <el-form-item class="short_select" :prop="item.name" :rules="{ required: item.required, validator: validatePass, trigger: 'change' }">
            <el-select v-model="item.value.id" size="small" filterable placeholder="请选择版本" @change="(v)=>selectVersion(v,item)">
              <el-option v-for="(item1) in datasetVersionList" :key="item1.id" :label="item1.name" :value="item1.id">
              </el-option>
            </el-select>
          </el-form-item>
        </div>
        <!-- </div> -->

      </el-form-item>
    </el-form>
  </div>
</template>

<script>
import { debounce, cloneDeep } from 'lodash'
import { getDatasets, getDatasetsVersion } from '@/api/flow.service'
import { _localStorage } from '@/plugins/storage'
export default {
  name: 'EditOrder',
  props: {
    formData: {
      type: Object,
      default: () => ({})
    },
    graph: {
      type: Object,
      default: () => ({})
    }
  },
  data() {
    const validatePass = (rule, value, callback) => {
      const val = this.orderFormData.run_params.find(item => item.name === rule.field)
      if (val.field === 'select' && !val.value.id) {
        callback(new Error(`请选择数据集`))
      } else if (rule.required && !val.value) {
        callback(new Error(`请输入${rule.field}`))
      } else {
        callback()
      }
    }
    return {
      mapVisible: false,
      mode: '',
      orderFormData: {
        name: '',
        description: ''
      },
      val: [],
      graphData: [],
      rules: [

      ],
      spaceId: _localStorage.space_id,
      datasetList: [],
      datasetVersionList: [],
      validatePass,
      manage: _localStorage.manage
    }
  },
  computed: {
    isVisibile: {
      get() {
        return this.dialogVisibleAddOrder
      }
    },
    disabled() {
      const status = this.$store.state.flow.run_status
      return (!!status && status !== 'READY') || !this.manage
    }
  },
  watch: {
    formData: {
      handler(val) {
        this.orderFormData = Object.assign({}, this.orderFormData, val)
        if (this.orderFormData.run_params.find(i => i.field === 'select')) {
          this.initDataset()
          this.initForm()
        }
      },
      deep: true,
      immediate: true
    }
  },
  // created() {
  //   this.initDataset()
  //   this.initForm()
  // },
  mounted() {
    // 实时展示连接桩状态
    this.graphData = this.graph.toJSON().cells || []
    this.graph.on('edge:connected', ({ isNew, edge }) => {
      this.graphData = this.graph.toJSON().cells || []
    })
    this.graph.on('edge:removed', ({ isNew, edge }) => {
      this.graphData = this.graph.toJSON().cells || []
    })
  },
  methods: {
    initForm() {
      this.formData.run_params.forEach((item) => {
        if (item.value) {
          this.getVersion(item.value.name)
        }
      })
    },
    checkDataSet(v, item) {
      console.log(v)
      item.default = v[1]
    },
    async initDataset() {
      const temp = await getDatasets(this.spaceId) || {}
      this.datasetList = temp.data.data || []
    },
    async getVersion(name) {
      const temp = await getDatasetsVersion(this.spaceId, name) || {}
      this.datasetVersionList = temp.data.data || []
    },
    // 数据选择
    selectDataset(val, item) {
      if (item.value) {
        item.value.name = val
        delete item.value.id
      } else {
        item.value = {
          name: val
        }
      }
      this.datasetVersionList = []
      this.getVersion(val)
    },
    // 版本选择
    selectVersion(val, item) {
      item.value.id = val

      console.log(item)
    },
    isLink(id) {
      const edge = this.graphData.filter(item => item.shape === 'edge')
      const result = edge.find(item => item.source && item.target && (item.source.port === id || item.target.port === id))
      return !!result
    },
    // 收集表单数据
    getFormValid() {
      return new Promise((resolve, reject) => {
        this.$refs.orderForm.validate((valid) => {
          if (valid) {
            return resolve()
          } else {
            return reject()
          }
        })
      })
    },
    handlerChange() {
      this.$emit('updateCellData', cloneDeep(this.orderFormData))
    },
    debounceHandler: debounce(function () {
      this.handlerChange()
    }, 1000)
  }
}
</script>
<style lang="scss" scoped>
::v-deep .el-form-item__label {
  color: #5e636d;
}
/deep/ .form-group-dataset {
  display: flex;
}
/deep/ .form-group-dataset .long_select .el-input {
  width: 170px !important;
  margin-right: 10px;
}
/deep/ .form-group-dataset .short_select .el-input {
  width: 120px !important;
}
/deep/ .form-group-dataset .el-form-item__error {
  margin-left: 0;
}
</style>
