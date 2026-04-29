<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2019-08-21 16:01:02
 * @LastEditors: mayako
 * @LastEditTime: 2019-12-12 18:40:57
 -->
<template>
  <el-select v-model="myValue" v-loading="loading" :element-loading-spinner="loadingConfig.loadingIcon" placeholder="请选择" @change="change">
    <el-option v-for="item in list" :key="item.name" :label="item.name" :value="item.value">
    </el-option>
  </el-select>
</template>

<script>
export default {
  name: 'Select',
  props: {
    value: {
      type: Number,
      default: 1
    },
    pid: {
      type: String,
      default: null
    }
  },
  data () {
    return {
      myValue: this.value,
      loading: false,
      list: []
    }
  },
  watch: {
    value (newVal) {
      this.myValue = newVal
    },
    myValue (newVal) {
      this.$emit('input', newVal)
    }

  },
  mounted () {
    // 判断是否符合获取
    this.init()
  },
  methods: {
    change (value) {
      this.myValue = value
    },
    getList () {
      return new Promise((resolve, reject) => {
        resolve([{
          name: '123',
          value: 1
        }, {
          name: '321',
          value: 2
        }])
      })
    },
    init () {
      this.getList().then((res) => {
        this.list = res
        const ii = this._.find(res, { value: this.value })
        if (res.length > 0 && ii) {
          this.change(this.value)
        } else {
          this.change('')
        }
        this.loading = false
      })
    }
  }
}
</script>

<style>
</style>
