<!--
 * @Description: 批量图像增强
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-04 15:40:42
 * @LastEditors: lym
 * @LastEditTime: 2024-08-23 15:13:51
-->
<template>
  <div class="batch-image-enhanced-container">
    <div class="top_attribute_box">
      <div class="skip_box">
        <div class="handle_box">
          <el-button type="info" size="mini" @click="previousPage()">{{ $t('common.prev') }}</el-button>
          <div class="number_div">
            <div class="number_box">
              <p class="current">{{ page }} /&nbsp;</p>
              <p class="totalPage">{{ totalPage }}</p>
            </div>
            {{ $t('common.jump') }}&nbsp;&nbsp;
            <input v-model="skipNumber" class="input_skip input_color el-input__inner" @keyup="replaceSkipPage($event)">
            &nbsp;&nbsp;{{ $t('common.page') }}
          </div>
          <el-button type="info" size="mini" @click="nextPage()">{{ $t('common.next') }}</el-button>
        </div>
      </div>
    </div>
    <div class="content_box">
      <!-- 画板 -->
      <div class="center_canvas_box" :style="isEnhancePage ? {'width': `100%`,'height': `${maxHeight}px`} :{'width': `${maxWidth}px`,'height': `${maxHeight}px`}">
        <div class="list-content-pic">
          <div v-for="(item) in imageList" :key="item.index" class="content-pic-item">
            <img :src="item.file_paths && item.file_paths.thumbnail_url ? urlImage(item.file_paths.thumbnail_url) : imageLoading">
            <p class="pic-index">{{ item.index }}</p>
            <el-tooltip class="item" effect="dark" :content="item.file_paths.filename" placement="top">
              <p class="pic-name">{{ item.file_paths.filename }}</p>
            </el-tooltip>
            <p :class="item.file_paths.enhancement_path ? 'pic-status' : 'pic-status-nohance'"><i class="iconfont status-icon" :class="item.file_paths.enhancement_path ? 'icon-Done' : 'icon-Synk'"></i>{{ item.file_paths.enhancement_path ? $t('common.isEnhance') : $t('common.noEnhance') }}</p>
          </div>
          <!-- <div v-for="(item) in 40" :key="item" class="content-pic-item">
            <img :src="imageLoading">
            <p class="pic-index">{{ item }}</p>
            <el-tooltip class="item" effect="dark" content="1111" placement="top">
              <p class="pic-name">111111</p>
            </el-tooltip>
            <p :class="item ? 'pic-status' : 'pic-status-nohance'"><i class="iconfont status-icon" :class="item ? 'icon-Done' : 'icon-Synk'"></i>{{ item ? '已增强' : '未增强' }}</p>
          </div> -->
        </div>
      </div>
      <div v-if="!isEnhancePage" class="left_position_box" :style="{width: `calc(100% - ${maxWidth}px)`,'height': `${maxHeight}px`}">
        <div class="params_import">
          <p class="import_title">{{ $t('common.reuse') }}</p>
          <div class="import_btn">
            <el-button size="mini" :disabled="!isCanOperate" @click="toPaste">{{ $t('common.paste') }}</el-button>
            <el-button size="mini" :disabled="!isCanOperate" @click="operateImportParame">{{ $t('common.import') }}</el-button>
          </div>
        </div>
        <div class="params_show">
          <p class="import_title">{{ $t('common.args') }}</p>
          <div class="params_list">
            <p class="list_item"><span>{{ $t('common.color') }}：</span><span>{{ paramsShow.hue }}</span></p>
            <p class="list_item"><span>{{ $t('common.contrast') }}：</span><span>{{ paramsShow.contrast }}</span></p>
            <p class="list_item"><span>{{ $t('common.brightness') }}：</span><span>{{ paramsShow.brightness }}</span></p>
            <p class="list_item"><span>{{ $t('common.saturation') }}：</span><span>{{ paramsShow.saturation }}</span></p>
            <p class="list_item"><span>{{ $t('common.vibrance') }}：</span><span>{{ paramsShow.vibrance }}</span></p>
            <p class="list_item"><span>{{ $t('common.sharpen') }}：</span><span>{{ paramsShow.sharpen }}</span></p>
          </div>
        </div>
        <div class="params_show params_monitor">
          <p class="import_title">{{ $t('common.monitoring') }}</p>
          <div class="params_list">
            <p class="list_item"><span>{{ $t('common.status') }}：</span><span>{{ enhancedResult.status | statusFilter }}</span></p>
            <p class="list_item"><span>{{ $t('common.schedule') }}：</span><span>{{ enhancedResult.enhanced || '-' }} / {{ enhancedResult.total || '-' }}</span></p>
          </div>
          <div class="import_btn status_btn">
            <el-button v-if="waitingShow(enhancedResult.status)" size="mini" :disabled="!isCanOperate" @click="operateTask('CANCEL', $t('common.cancel'))">{{ $t('common.cancel') }}</el-button>
            <el-button v-if="stopShow(enhancedResult.status)" size="mini" :disabled="!isCanOperate" @click="operateTask('STOP', $t('common.stop'))">{{ $t('common.stop') }}</el-button>
          </div>
        </div>
      </div>
    </div>
    <div class="top_attribute_box bottom_attr_box" style="height:41px">
      <div class="button_box">
        <el-button size="mini" type="info" :disabled="!isCanOperate || JSON.stringify(enhancedResult) === '{}'" class="save_button result_button" @click="checkResult">{{ isEnhancePage ? $t('common.back') : $t('common.result') }}</el-button>
        <!-- 增强结果页不显示此按钮 -->
        <el-tooltip placement="top" :disabled="JSON.stringify(enhancedResult) === '{}'">
          <div slot="content">{{ $t('common.tip1') }}</div>
          <el-button v-if="!isEnhancePage" size="mini" type="info" class="save_button" :disabled="!isCanOperate" @click="toBatchenhance(true)">{{ $t('common.batchEnhance') }}</el-button>
        </el-tooltip>
        <!-- 增强结果页 -->
        <el-tooltip v-if="isEnhancePage && isCanClear(enhancedResult.status)" placement="top">
          <div slot="content">{{ $t('common.tip2') }}</div>
          <el-button :loading="clearLoading" size="mini" type="info" :disabled="!isCanOperate" class="save_button" @click="clearTask()">{{ $t('common.clear') }}</el-button>
        </el-tooltip>
        <el-tooltip v-if="isEnhancePage && isCanSubmit(enhancedResult.status)" placement="top">
          <div slot="content">{{ $t('common.tip3') }}</div>
          <el-button :loading="submitLoading" size="mini" type="info" :disabled="!isCanOperate" class="save_button" @click="removeEnhancedResule()">{{ $t('common.confirm') }}</el-button>
        </el-tooltip>
      </div>
    </div>
    <!-- 参数导入 -->
    <ImportParams v-if="isImportParams" @closeDialog="operateImportParame" @submitParams="getParams" />
    <!-- 批量增强 -->
    <BatchEnhance v-if="isBatchEnhance" :total-count="totalCount" :enhanced-parameters="paramsShow" @closeDialog="toBatchenhance" />
  </div>
</template>
<script>
import {
  getImageList,
  getEnhancedImageList,
  getEnhanceTaskStatus,
  deleteEnhancedTask,
  removeEnhancedResule,
  updateTask
} from '@/api/image.service'
import { _localStorage } from '@/plugins/storage'
import ImportParams from './components/import-params.vue'
import BatchEnhance from './components/batch-enhance.vue'

export default {
  name: 'BatchImageTask',
  components: { ImportParams, BatchEnhance },
  data() {
    return {
      page: 1, // 当前页数
      limit: 30,
      percentage: 0,
      imgWidth: 0, // 图片的真实宽度
      imgHeight: 0,
      width: 0, // 用户画出框的宽度
      height: 0,
      maxWidth: 600, // 图片最大宽度（即外层div宽度）
      maxHeight: 500,
      loading: false,
      skipNumber: '', // 跳转数量
      projectInfoStatus: false,
      spaceId: _localStorage.space_id,
      annotaionId: _localStorage.annotation_id,
      workspaceId: _localStorage.workspace_id,
      taskType: _localStorage.task_type,
      file: JSON.parse(_localStorage.file),
      origin: _localStorage.origin,
      imageList: [], // 所有图片列表
      totalPage: 1, // 总页数
      imageLoading: require('@/assets/images/imageLoading.gif'), // eslint-disable-line
      isImportParams: false, // 导入参数弹框
      isBatchEnhance: false, // 批量增强弹框
      paramsShow: {
        // 色调
        hue: '-',
        // 对比度
        contrast: '-',
        // 亮度
        brightness: '-',
        // 饱和度
        saturation: '-',
        // 自然饱和度
        vibrance: '-',
        // 锐化
        sharpen: '-'
      },
      enhancedResult: {}, // 增强结果
      enhanceTaskId: '', // 正在增强的任务id
      enhanceStatus: '', // 当前的增强状态
      enhanceTimer: null, // 获取增强状态
      enhanceListTimer: null, // 增强图片列表
      isEnhancePage: false, // 是否是在增强结果页
      submitLoading: false, // 确认loading
      clearLoading: false, // 清除loading
      totalCount: 0 // 所有的图片
    }
  },
  computed: {
    // 用户是否具有权限进行操作。两种用户可以进行操作 1.标注任务管理权限 2.协作任务的协作者
    isCanOperate() {
      // 权限树中给予的权限，是否为管理权限
      const isCanManage = JSON.parse(_localStorage.isCanManage)
      // 是否为协作者
      let isUser = false
      const annotationInfo = _localStorage.annotationInfo
      if (annotationInfo) {
        const userName = _localStorage.userName
        // 当前用户是否在协作者用户列表中
        isUser = JSON.parse(annotationInfo).workers.some(item => item.username === userName)
      }
      return isCanManage || isUser
    },
    urlImage() {
      // eslint-disable-next-line
      return function (val) {
        if (window.location.hostname === 'localhost') {
          const api = 'http://10.50.120.5:38449'
          return `${api}${val}`
        }
        return `${_localStorage.origin}${val}`
      }
    },
    // 取消排队是否显示
    waitingShow() {
      return function(status) {
        return status === 'WAITING'
      }
    },
    // 终止是否显示
    stopShow() {
      // READY: '等待创建',
      return function(status) {
        const statusArr = ['CREATING', 'PENDING', 'RUNNING']
        return statusArr.includes(status)
      }
    },
    // 增强结果是否可以清除
    isCanClear() {
      return function(status) {
        const statusArr = ['STOP', 'CANCEL', 'SUCCESS', 'FAILED', 'DELETED', 'READY'] // eslint-disable-line
        return statusArr.includes(status)
      }
    },
    // 是否确认增强结果
    isCanSubmit() {
      return function(status) {
        const statusArr = ['SUCCESS']
        return statusArr.includes(status)
      }
    }
  },
  created() {
    // 自适应
    this.dynamicsizes()
    // 获取图片列表
    this.getImageList()
    // 查看当前是否有任务执行
    this.getEnhanceTaskStatus()
  },
  beforeDestroy() {
    clearInterval(this.enhanceTimer)
    this.enhanceTimer = null
    clearInterval(this.enhanceListTimer)
    this.enhanceListTimer = null
  },

  destroyed() {
    clearInterval(this.enhanceTimer)
    this.enhanceTimer = null
    clearInterval(this.enhanceListTimer)
    this.enhanceListTimer = null
  },
  methods: {
    // 根据分辨率获取缩略图首屏数据
    dynamicsizes() {
      // 分辨率界限
      const screenBoundWidth = [801, 1025, 1281, 1367, 1441, 1601, 1681, 1921] // eslint-disable-line
      const screenBoundHeight = [601, 769, 801, 901, 1081, 1201]
      const indexWidth = screenBoundWidth.findIndex(item => item > document.body.clientWidth) // window.screen.width
      const indexHeight = screenBoundHeight.findIndex(item => item > document.body.clientHeight) // window.screen.height
      let maxWidth = 800
      let maxHeight = 600
      switch (indexWidth) {
        case 0:
          maxWidth = 420
          break
        case 1:
          maxWidth = 644
          break
        case 2:
          maxWidth = 900
          break
        case 3:
          maxWidth = 986
          break
        case 4:
          maxWidth = 1060
          break
        case 5:
          maxWidth = 1220
          break
        case 6:
          maxWidth = 1300
          break
        case 7:
          maxWidth = 1540
          break
        default:
          maxWidth = 1560
      }
      switch (indexHeight) {
        case 0:
          maxHeight = 355
          break
        case 1:
          maxHeight = 400
          break
        case 2:
          maxHeight = 500
          break
        case 3:
          maxHeight = 580
          break
        case 4:
          maxHeight = 660
          break
        case 5:
          maxHeight = 780
          break
      }
      this.maxWidth = maxWidth
      this.maxHeight = maxHeight
    },
    // 获取工作台所有图片列表
    getImageList() {
      const params = {
        file_type: 'image',
        page: this.page,
        limit: this.limit
      }
      getImageList(this.spaceId, this.workspaceId, params).then((res) => {
        this.imageList = res.data.data
        this.totalPage = res.data.total_page
        this.totalCount = res.data.total_count
      })
    },
    // 获取增强后的图片
    getEnhancedImageList() {
      const params = {
        page: this.page,
        limit: this.limit
      }
      getEnhancedImageList(this.spaceId, this.enhanceTaskId, params).then((res) => {
        this.imageList = res.data.data
        this.totalPage = res.data.total_page
        // 若当前增强未完成，就定时刷新列表
        clearInterval(this.enhanceListTimer)
        this.enhanceListTimer = null
        // 运行中状态需要轮询获取列表
        if (this.enhanceStatus === 'RUNNING') {
          // 未完成
          this.enhanceListTimer = setInterval(() => {
            this.getEnhancedImageList()
          }, 5000)
        }
        // 增强完成
        // if (this.enhanceStatus === 'SUCCESS') {
        //   clearInterval(this.enhanceListTimer)
        //   this.enhanceListTimer = null
        //   this.getEnhancedImageList()
        // }
      })
    },
    // 查看批量增强的任务状态
    getEnhanceTaskStatus() {
      getEnhanceTaskStatus(this.spaceId, {
        data_workspace_id: this.workspaceId
      }).then((res) => {
        if (JSON.stringify(res.data) === '{}') {
          this.enhancedResult = {}
          this.enhanceTaskId = ''
          this.enhanceStatus = ''
        } else {
          this.enhancedResult = res.data
          this.enhanceTaskId = res.data.id
          this.enhanceStatus = res.data.status
          // 若当前增强未完成，就定时刷新状态
          clearInterval(this.enhanceTimer)
          this.enhanceTimer = null
          // 这三种状态不需要轮询
          if (this.enhanceStatus !== 'FAILED' && this.enhanceStatus !== 'SUCCESS' && this.enhanceStatus !== 'READY') {
          // 未完成
            this.enhanceTimer = setInterval(() => {
              this.getEnhanceTaskStatus()
            }, 5000)
          }
        }
      })
    },
    // 删除增强任务
    clearTask() {
      this.clearLoading = true
      deleteEnhancedTask(this.spaceId, this.enhanceTaskId).then((res) => {
        this.$message({
          message: this.$t('common.clearSuccess'),
          type: 'success'
        })
        // 返回列表页
        this.checkResult()
        // 重新获取状态
        this.getEnhanceTaskStatus()
      }).finally(() => {
        this.clearLoading = false
      })
    },
    // 更新任务状态
    operateTask(status, msg) {
      updateTask(this.spaceId, this.enhanceTaskId, { status }).then((res) => {
        this.$message({
          message: `${msg}${this.$t('common.success')}`,
          type: 'success'
        })
        // 重新获取状态
        this.getEnhanceTaskStatus()
      })
    },
    // 迁移增强结果
    removeEnhancedResule() {
      this.submitLoading = true
      removeEnhancedResule(this.spaceId, this.enhanceTaskId, {
        data_workspace_id: this.workspaceId
      }).then((res) => {
        this.$message({
          message: this.$t('common.removeSuccess'),
          type: 'success'
        })
        // 返回列表页
        this.checkResult()
        // 重新获取状态
        this.getEnhanceTaskStatus()
      }).finally(() => {
        this.submitLoading = false
      })
    },
    // 粘贴参数
    toPaste() {
      const JsonData = _localStorage.jsonData
      if (JsonData) {
        this.paramsShow = JSON.parse(JsonData)
      } else {
        this.$message({
          message: this.$t('common.tip4'),
          type: 'warning'
        })
      }
    },
    // 去导入参数
    operateImportParame(flag = true) {
      this.isImportParams = flag
    },
    getParams(params) {
      this.operateImportParame(false)
      if (JSON.stringify(params) !== '{}') {
        this.paramsShow = params
      }
    },
    // 查看增强结果
    checkResult() {
      this.page = 1
      this.totalPage = 1
      this.imageList = []
      this.isEnhancePage = !this.isEnhancePage
      // 如果是增强列表页
      if (this.isEnhancePage) {
        clearInterval(this.enhanceTimer)
        this.enhanceTimer = null
        this.getEnhanceTaskStatus()
        this.getEnhancedImageList()
      } else {
        // 不获取列表只获取状态
        clearInterval(this.enhanceListTimer)
        this.enhanceListTimer = null
        this.getImageList()
      }
    },
    // 批量增强
    toBatchenhance(flag) {
      if (flag) {
        if (this.paramsShow.hue === '-') {
          this.$message({
            showClose: true,
            message: this.$t('common.tip5'),
            type: 'warning'
          })
          return
        }
        if (this.enhanceStatus !== '') {
          this.$message({
            showClose: true,
            message: this.$t('common.tip6'),
            type: 'warning'
          })
          return
        }
        this.isBatchEnhance = flag
      } else {
        // 关闭弹框
        this.isBatchEnhance = flag
        // 获取增强状态
        this.getEnhanceTaskStatus()
      }
    },
    // 上一页
    async previousPage() {
      // 边界判断
      if (this.page === 1) {
        // this.page = 1
        this.$message({
          showClose: true,
          message: this.$t('common.isFirst'),
          type: 'warning'
        })
        return
      } else {
        this.page -= 1
        this.isEnhancePage ? this.getEnhancedImageList() : this.getImageList()
      }
    },
    // 下一张
    async nextPage() {
      // 边界判断
      if (this.page === this.totalPage) {
        this.$message({
          showClose: true,
          message: this.$t('common.isLast'),
          type: 'warning'
        })
        return
      } else {
        this.page += 1
        this.isEnhancePage ? this.getEnhancedImageList() : this.getImageList()
      }
    },
    // 过滤跳转数据
    replaceSkipPage(e) {
      this.skipNumber = this.skipNumber.replace(/[^\d]/g, '')
      if (e.code === 'Enter') {
        this.skipPageNumber()
      }
    },
    // 跳转到xx页
    skipPageNumber() {
      if (Number(this.skipNumber) > 0 && Number(this.skipNumber) <= Number(this.totalPage)) {
        this.page = Number(this.skipNumber)
        this.isEnhancePage ? this.getEnhancedImageList() : this.getImageList()
      } else {
        this.$message({
          showClose: true,
          message: this.$t('common.pageLimit'),
          type: 'warning'
        })
      }
    }
  }
}

</script>
<style lang="scss" scoped>
@import './index.scss';
</style>
