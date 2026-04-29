<!--
 * @Description: 公用搜索头部栏
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-08-12 16:26:08
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-10-26 14:28:34
-->
<template>
  <el-row :gutter="20" class="header-container">
    <el-col
      :xl="24"
      :lg="24"
      :md="24"
      :sm="24"
      :xs="24"
      class="header-col"
    >
      <div class="header-left header-column-align">
        <!-- tool-bar 左侧 -->
        <div v-for="(leftItem,index) in option.leftOption.fieldsList" :key="index">
          <el-button
            v-if="leftItem.type === 'Button' && (checkModulePermission(leftItem.permission,permission,2))"
            class="header-item mr-10"
            :type="leftItem.btnType || 'primary'"
            :icon="leftItem.icon || 'el-icon-plus'"
            @click="leftItem.click"
          >{{ leftItem.btnText }}</el-button>
          <Select
            v-if="leftItem.type === 'Select'"
            v-model="form[leftItem.field]"
            :element-loading-spinner="loadingConfig.icon"
            :have-label-text="false"
            :list="leftItem.list"
            :clearable="leftItem.clearable"
            size="medium"
            :placeholder="leftItem.placeholder"
            class="header-item mr-10"
            @change="val => valueChange(val,leftItem.field)"
          />
        </div>
      </div>
      <!-- tool-bar 右侧 -->
      <div class="header-right header-column-align">
        <div v-for="(rightItem,index) in option.rightOption.fieldsList" :key="index">
          <Select
            v-if="rightItem.type === 'Select'"
            v-model="form[rightItem.field]"
            :element-loading-spinner="loadingConfig.icon"
            :have-label-text="false"
            :list="rightItem.list"
            :clearable="rightItem.clearable"
            size="medium"
            :placeholder="rightItem.placeholder"
            class="header-item mr-10"
            @change="val => valueChange(val,rightItem.field)"
          />
          <KeywordSearchInput
            v-if="rightItem.type === 'KeywordSearchInput'"
            v-model="form[rightItem.field]"
            :placeholder="rightItem.placeholder"
            class="header-item mr-10"
            @change="val => inputChange(val,rightItem.field)"
          />
          <el-button
            v-if="rightItem.type === 'Button'"
            class="header-item"
            :icon="rightItem.icon"
            :type="rightItem.type"
            :size="rightItem.size"
            @click="refresh"
          >{{ rightItem.btnText }}</el-button>
        </div>
      </div>
    </el-col>
  </el-row>
</template>

<script>
import { debounce } from 'lodash'
import Select from '@/components/Select'
import KeywordSearchInput from '@/components/KeywordSearchInput/index.vue'
import { mapState } from 'vuex'

export default {
  components: {
    Select,
    KeywordSearchInput
  },
  props: {
    option: {
      type: Object,
      default: () => ({})
    }
  },
  data() {
    return {
      form: {},
      isRefesh: false
    }
  },
  computed: {
    ...mapState('user', [
      'permission'
    ])
  },
  methods: {
    // KeywordSearchInput搜索
    inputChange(val, field) {
      this.$set(this.form, field, val)
      this.debounceSearch()
    },
    // KeywordSearchInput防抖
    debounceSearch: debounce(function() {
      this.$emit('toQuerySearch', this.form)
    }, 500),
    // select value change
    valueChange(val, field) {
      this.$set(this.form, field, val)
      this.$emit('toQuerySearch', this.form)
    },
    // 刷新
    refresh() {
      this.form = {}
      this.$emit('toQuerySearch', this.form)
    }
  }
}
</script>

<style lang="scss" scope>
.header-column-align {
  display: flex;
  align-items: center;
}
.header-column-align div:nth-last-child(1) .header-item {
  margin-right: 0;
}
</style>
