/*
 * @Description: 列表首页公共的一些方法（含新增修改modal）
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-09-07 14:30:17
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-09-28 14:59:07
 */
import { handleConfirm } from '@/utils/confirm'
import { messageInfo } from '@/utils/message'
export default {
  name: 'indexCommen',
  data() {
    return {
      operateStrategyFlag: false,
      modalType: 'add',
      rowItemSelected: {}, // 编辑的
      searchForm: {} // 搜索栏数据
    }
  },
  created() {
    // 列表查询
    this.handleQueryList()
  },
  methods: {

    /* 搜索栏搜索
    * searchForm: search bar 返回的搜索数据
    */
    handleBarSearch(searchForm) {
      this.searchForm = searchForm
      this.handleQueryList()
    },

    /* 新建or修改Modal
    * visflag: 弹窗的显示隐藏
    * type: 弹窗的新增or编辑
    * refreshFlag: 是否需要重新获取配置
    */
    handleOperateStrategy(visflag, type, refreshFlag = false) {
      // 显示隐藏
      this.operateStrategyFlag = visflag
      // 新建or编辑
      visflag ? this.modalType = type : null
      // 获取列表
      refreshFlag ? this.handleQueryList() : null
    },

    /* 列表数据编辑
    * index
    * row
    */
    editConfig(index, row) {
      this.rowItemSelected = row
      this.handleOperateStrategy(true, 'edit')
    },

    /* 列表删除
    * index: 删除数据所在index
    * request: 请求接口
    * params: 请求参数
    * title: 弹框标题
    * content: content内容
    */
    commenDeleteConfig(index, params, request, title, content) {
      handleConfirm('delete', title, content).then(() => {
        request(params).then((res) => {
          messageInfo(this.$t('common.deletedSuccessfully'))
          this.handleQueryList()
        })
      }).catch(() => {})
    }
  }
}
