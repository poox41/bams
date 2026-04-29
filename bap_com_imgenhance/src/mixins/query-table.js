/*
 * @Description: table 分页搜索
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-08-02 14:58:07
 * @LastEditors: liuhongbin
 * @LastEditTime: 2021-10-20 09:56:17
 */
export default {
  data() {
    return {
      tableList: [], // table数据
      queryParams: {},
      loading: false,
      total: 0,
      currentPage: 1,
      pageSize: 10
    }
  },
  methods: {
    // 统一请求
    query(serviceRequest, params) {
      this.loading = true
      if (serviceRequest) {
        this.serviceRequest = serviceRequest
      }
      if (params) {
        // 传入查询参数时需要重置currentPage
        this.currentPage = 1
        this.queryParams = Object.assign({}, params) // 缓存查询参数
      }
      const upParams = {
        ...this.queryParams,
        page: this.currentPage,
        page_size: this.pageSize
      }
      return this.serviceRequest(upParams).then((res) => {
        const { items, paginate } = res.data
        this.tableList = items
        this.total = paginate && paginate.total ? paginate.total : 0
        return res
      }
      ).finally(() => {
        this.loading = false
      })
    },
    // pagesize修改
    handleSizeChange(pageSize) {
      this.pageSize = pageSize
      this.currentPage = 1
      this.handleCurrentChange(this.currentPage)
    },
    // 分页跳转
    handleCurrentChange(currentPage) {
      this.currentPage = currentPage
      this.query()
    }
  }
}
