<!--
 * @Description: 批量图像增强
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-04 15:40:42
 * @LastEditors: lym
 * @LastEditTime: 2024-08-21 16:55:21
-->
<template>
  <div class="video-frame-container">
    <div v-if="isVideoResultPage" class="result_attribute_box">
      <div class="skip_box">
        <div class="handle_box">
          <el-button type="info" size="mini" @click="previousPage()">{{ $t('engineering.prev') }}</el-button>
          <div class="number_div">
            <div class="number_box">
              <p class="current">{{ page }} /&nbsp;</p>
              <p class="totalPage">{{ totalPage }}</p>
            </div>
            {{ $t('engineering.jump') }}&nbsp;&nbsp;
            <input v-model="skipNumber" class="input_skip input_color el-input__inner" @keyup="replaceSkipPage($event)">
            &nbsp;&nbsp;{{ $t('engineering.page') }}
          </div>
          <el-button type="info" size="mini" @click="nextPage()">{{ $t('engineering.next') }}</el-button>
        </div>
      </div>
    </div>
    <div class="content_box">
      <!-- 画板 -->
      <div v-if="!isVideoResultPage" class="center_canvas_box">
        <div v-loading="preLoading" class="list-content-video" :style="{'width': `${maxWidth}px`,'height': `${maxHeight}px`}">
          <!-- @timeupdate="onPlayerTimeupdate($event)" @click="fullScreen" @fullscreenchange="onFullscreenChange($event)" style="object-fit:fill"  :x5-video-player-fullscreen="true"-->
          <video-player
            ref="videoPlayer"
            class="video-player vjs-custom-skin"
            :style="{'object-fit':fill}"
            :playsinline="true"
            :options="playerOptions"
            @loadeddata="onPlayerLoadeddata($event)"
            @pause="onPlayerPause($event)"
            @play="onPlayerPlay($event)"
          ></video-player>
        </div>
        <div class="right_position_box" :style="{width: `calc(100% - ${maxWidth}px)`,'height': `${maxHeight}px`}">
          <el-form ref="form" :model="form" :rules="rules" @submit.native.prevent>
            <div class="params_import">
              <p class="import_title">{{ $t('engineering.chooseVideo') }}</p>
              <div class="import_btn">
                <el-form-item prop="video_name">
                  <el-select v-model="form.videoItem" filterable value-key="index" :placeholder="$t('engineering.videoTips')" size="mini" @change="changeVedioSource">
                    <el-option v-for="(item) in vedioList" :key="item.index" :label="item.file_paths.filename" :value="item">
                    </el-option>
                  </el-select>
                </el-form-item>
              </div>
            </div>
            <div class="params_show">
              <p class="import_title">{{ $t('engineering.frame') }}</p>
              <div class="params_list">
                <p class="list_item frame_type"><span>{{ $t('engineering.frameType') }}</span><span>
                  <el-form-item prop="videoframe_type">
                    <el-select v-model="form.videoframe_type" :placeholder="$t('engineering.frameTypeTips')" size="mini">
                      <el-option v-for="(item, index) in videoframeTypeList" :key="index" :label="item.name" :value="item.type">
                      </el-option>
                    </el-select>
                  </el-form-item></span>
                </p>
                <p class="list_item veido_time">
                  <span>{{ $t('engineering.videoframe_parameters') }}</span>
                  <el-form-item prop="videoframe_parameters">
                    <el-input v-model="form.videoframe_parameters" :disabled="!duration" onkeyup="value=value.replace(/[^\d]/g,'')" size="mini"></el-input><span class="frame_tit">&nbsp;&nbsp;{{ $t('engineering.secondsForOneFrame') }}</span>
                  </el-form-item>
                </p>
              </div>
            </div>
          </el-form>
          <div class="params_show params_monitor">
            <div class="params_list">
              <p class="list_item"><span>{{ $t('engineering.status') }}</span><span>{{ videoResult.status | statusFilter }}</span></p>
            </div>
            <div class="import_btn status_btn">
              <el-button v-if="waitingShow(videoResult.status)" size="mini" :disabled="!isCanOperate" @click="operateTask('CANCEL', $t('engineering.cancel'))">{{ $t('engineering.cancel') }}</el-button>
              <el-button v-if="stopShow(videoResult.status)" size="mini" :disabled="!isCanOperate" @click="operateTask('STOP', $t('engineering.stop'))">{{ $t('engineering.stop') }}</el-button>
            </div>
          </div>
        </div>
      </div>
      <!-- 抽帧结果页 -->
      <div v-if="isVideoResultPage" class="center_result_box " :style="{'width': `100%`,'height': `${maxHeight-51}px`}">
        <div class="list-content-pic">
          <div v-for="(item) in imageList" :key="item.index" class="content-pic-item">
            <!-- <img :src="imageLoading"> -->
            <img :src="item.file_paths && item.file_paths.thumbnail_url ? urlImage(item.file_paths.thumbnail_url) : imageLoading">
            <p class="pic-index">{{ item.index }}</p>
            <el-tooltip class="item" effect="dark" :content="item.file_paths.filename" placement="top">
              <p class="pic-name">{{ item.file_paths.filename }}</p>
            </el-tooltip>
          </div>
        </div>
      </div>
      <div class="top_attribute_box bottom_attr_box" style="height:41px">
        <div class="button_box">
          <el-button size="mini" type="info" :disabled="!isCanOperate || JSON.stringify(videoResult) === '{}'" class="save_button result_button" @click="checkResult">{{ isVideoResultPage ? $t('engineering.back') : $t('engineering.result') }}</el-button>
          <!-- 视频抽帧结果页不显示此按钮 -->
          <el-tooltip placement="top" :disabled="JSON.stringify(videoResult) === '{}'">
            <div slot="content">{{ $t('engineering.noFinish') }}</div>
            <el-button v-if="!isVideoResultPage" size="mini" type="info" class="save_button" :disabled="!isCanOperate" @click="beginDrawFrame(true)">{{ $t('engineering.start') }}</el-button>
          </el-tooltip>
          <!-- 视频抽帧结果页 -->
          <el-tooltip v-if="isVideoResultPage && isCanClear(videoResult.status)" placement="top">
            <div slot="content">{{ $t('engineering.clearTip') }}</div>
            <el-button :loading="clearLoading" size="mini" type="info" :disabled="!isCanOperate" class="save_button" @click="clearTask()">{{ $t('engineering.clear') }}</el-button>
          </el-tooltip>
          <el-tooltip v-if="isVideoResultPage && isCanSubmit(videoResult.status)" placement="top">
            <div slot="content">{{ $t('engineering.confirmTip') }}</div>
            <el-button :loading="submitLoading" size="mini" type="info" :disabled="!isCanOperate" class="save_button" @click="removeVideoResult()">{{ $t('engineering.confirm') }}</el-button>
          </el-tooltip>
        </div>
      </div>
      <!-- 开始抽帧 -->
      <DrawFrame ref="isDrawFrame" @toConfirmDrawFrame="confirmDrawFrame" />
    </div>
  </div>
</template>
<script>
import {
  getImageList,
  createVideoTask,
  getVideoTaskStatus,
  getVideoImageList,
  deleteVideoTask,
  removeVideoResult,
  updateTask
} from '@/api/image.service'
import { _localStorage } from '@/plugins/storage'
import { videoPlayer } from 'vue-video-player'
import 'video.js/dist/video-js.css'
import 'vue-video-player/src/custom-theme.css'
import DrawFrame from './components/draw-frame.vue'

export default {
  name: 'BatchImageTask',
  components: { videoPlayer, DrawFrame },
  data() {
    const parametersCheck = (rule, value, callback) => {
      if (value !== '') {
        if (Number(value) > this.duration) {
          callback(new Error(this.$t('engineering.timeInterval', {
            time: Math.floor(this.duration)
          })))
          this.form.videoframe_parameters = Math.floor(this.duration)
        } else if (Number(value) < 1) {
          this.form.videoframe_parameters = 1
          callback(new Error(this.$t('engineering.timeIntervalequels0')))
        } else {
          callback()
        }
      } else {
        callback(new Error(this.$t('engineering.noTimeIntervalequels')))
      }
    }
    return {
      page: 1, // 当前页数
      limit: 30,
      imgWidth: 0, // 图片的真实宽度
      imgHeight: 0,
      width: 0, // 用户画出框的宽度
      height: 0,
      maxWidth: 600, // 图片最大宽度（即外层div宽度）
      maxHeight: 500,
      loading: false,
      spaceId: _localStorage.space_id,
      annotaionId: _localStorage.annotation_id,
      workspaceId: _localStorage.workspace_id,
      taskType: _localStorage.task_type,
      file: JSON.parse(_localStorage.file),
      origin: _localStorage.origin,
      form: {
        videoItem: {},
        video_name: '',
        videoframe_type: 'interval',
        videoframe_parameters: ''
      },
      isDrawFrame: true,
      rules: {
        video_name: [{
          required: true,
          message: this.$t('engineering.videoTips'),
          trigger: 'change'
        }],
        videoframe_type: [{
          required: true,
          message: this.$t('engineering.frameTypeTips'),
          trigger: 'change'
        }],
        videoframe_parameters: [{
          required: true,
          trigger: 'blur',
          validator: parametersCheck
        }]
      },
      // vedioList: [
      //   'http://clips.vorwaerts-gmbh.de/big_buck_bunny.mp4',
      //   'https://cdn.theguardian.tv/webM/2015/07/20/150716YesMen_synd_768k_vp8.webm',
      //   'http://vfx.mtime.cn/Video/2019/02/04/mp4/190204084208765161.mp4'
      // ],
      vedioList: [],
      duration: 0, // 总时长
      preLoading: false, // 是否在视频加载中
      playerOptions: {
        playbackRates: [0.7, 1.0, 1.5, 2.0], // 播放速度
        autoplay: false, // 如果true,浏览器准备好时开始回放。
        muted: false, // 默认情况下将会消除任何音频。
        loop: false, // 导致视频一结束就重新开始。
        preload: 'auto', // 建议浏览器在<video>加载元素后是否应该开始下载视频数据。auto浏览器选择最佳行为,立即开始加载视频（如果浏览器支持）
        language: 'zh-CN',
        aspectRatio: '16:9', // 将播放器置于流畅模式，并在计算播放器的动态大小时使用该值。值应该代表一个比例 - 用冒号分隔的两个数字（例如"16:9"或"4:3"）
        fluid: true, // 当true时，Video.js player将拥有流体大小。换句话说，它将按比例缩放以适应其容器。
        sources: [{
          type: 'video/mp4',
          src: ''
        }],
        // poster: '你的封面地址',
        notSupportedMessage: this.$t('engineering.noVideo'), // 允许覆盖Video.js无法播放媒体源时显示的默认信息。
        controlBar: {
          timeDivider: true,
          durationDisplay: true,
          remainingTimeDisplay: false,
          fullscreenToggle: false // 全屏按钮
        }
      },
       imageLoading: require('@/assets/images/imageLoading.gif'), // eslint-disable-line
      videoStatus: '', // 视频抽帧任务状态
      videoResult: {}, // 视频抽帧结果
      videoTaskId: '', // 视频抽帧任务id
      isVideoResultPage: false, // 是否为视频结果页
      videoTimer: null, // 获取视频抽帧状态
      videoListTimer: null, // 增强视频抽帧列表
      imageList: [], // 视频抽帧结果
      totalPage: 0, // 视频抽帧结果页数
      skipNumber: '' // 跳转的页数
    }
  },
  computed: {
    videoframeTypeList() {
      return [
        { type: 'interval', name: this.$t('engineering.fixedInterval') }
        //  {type: 'exact', name: '精确时间'}
      ]
    },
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
          const api = 'http://10.70.12.140:31153'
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
  },
  beforeDestroy() {
    clearInterval(this.videoTimer)
    this.videoTimer = null
    clearInterval(this.videoListTimer)
    this.videoListTimer = null
  },
  destroyed() {
    clearInterval(this.videoTimer)
    this.videoTimer = null
    clearInterval(this.videoListTimer)
    this.videoListTimer = null
  },
  methods: {
    // 根据分辨率获取缩略图首屏数据
    dynamicsizes() {
      // 分辨率界限
      const screenBoundHeight = [601, 769, 801, 901, 1081, 1201]
      const indexHeight = screenBoundHeight.findIndex(item => item > document.body.clientHeight) // window.screen.height
      let maxHeight = 600
      switch (indexHeight) {
        case 0:
          maxHeight = 405
          break
        case 1:
          maxHeight = 450
          break
        case 2:
          maxHeight = 550
          break
        case 3:
          maxHeight = 630
          break
        case 4:
          maxHeight = 710
          break
        case 5:
          maxHeight = 830
          break
      }
      this.maxWidth = maxHeight * 16 / 9
      this.maxHeight = maxHeight
    },
    // 获取工作台所有视频列表
    getImageList() {
      const params = {
        file_type: 'video'
      }
      getImageList(this.spaceId, this.workspaceId, params).then((res) => {
        this.vedioList = res.data.data
        // 查看当前是否有任务执行
        this.getVideoTaskStatus()
      })
    },
    // 选择视频源
    changeVedioSource() {
      let videourl = ''
      const fileItem = this.form.videoItem.file_paths
      // 赋值以及初始化
      this.form.video_name = fileItem.filename
      this.duration = 0
      if (window.location.hostname === 'localhost') {
        const api = 'http://10.70.12.140:31153'
        videourl = `${api}${fileItem.file_url}`
      } else {
        videourl = `${_localStorage.origin}${fileItem.file_url}`
      }
      this.preLoading = true
      this.playerOptions.sources = [{
        type: 'video/mp4',
        src: videourl
      }]
      console.log(videourl)
      this.playerOptions.notSupportedMessage = this.$t('engineering.badVideo')
    },
    // 当播放器在当前播放位置下载数据时触发
    onPlayerLoadeddata(player) {
      console.log('总时长!', player.cache_.duration)
      this.duration = player.cache_.duration
      this.preLoading = false
    },
    // 播放
    onPlayerPlay(player) {
      player.play()
      // console.log('总时长!', player.cache_.duration)
    },
    // 暂停
    onPlayerPause(player) {
      console.log('player', player)
    },
    // 获取视频的播放进度
    onPlayerTimeupdate(player) {
      console.log('player', player)
      console.log('onPlayerTimeupdate!', player.cache_.currentTime)
    },
    // 开始抽帧
    beginDrawFrame(flag = false) {
      if (!this.duration) {
        this.$message({
          message: this.$t('engineering.loadVideo'),
          type: 'error'
        })
        return
      }
      if (this.videoStatus !== '') {
        this.$message({
          showClose: true,
          message: this.$t('engineering.hasTask'),
          type: 'warning'
        })
        return
      }
      if (flag) {
        this.$refs.form.validate((valid) => {
          if (!valid) {
            return
          }
          const total = Math.ceil(this.duration / Number(this.form.videoframe_parameters))
          this.$confirm(this.$t('engineering.Extract', {
            total
          }), this.$t('engineering.videoFrame'), {
            confirmButtonText: this.$t('engineering.confirm'),
            cancelButtonText: this.$t('engineering.cancel1'),
            closeOnClickModal: false,
            type: 'warning'
          }).then(() => {
            // this.isDrawFrame = flag
            this.$refs.isDrawFrame.show()
          }).catch(() => {
            console.log(this.$t('engineering.cancel2'))
          })
        })
      } else {
        // this.isDrawFrame = flag
      }
    },
    // 确认抽帧
    confirmDrawFrame(container_resource_json) {
      const params = {
        data_workspace_id: this.workspaceId,
        ...this.form,
        videoframe_parameters: this.form.videoframe_parameters,
        total: Math.ceil(this.duration / Number(this.form.videoframe_parameters)),
        container_resource_json
      }
      createVideoTask(this.spaceId, params).then((res) => {
        this.getVideoTaskStatus()
      })
    },
    // 获取视频抽帧状态
    getVideoTaskStatus() {
      getVideoTaskStatus(this.spaceId, {
        data_workspace_id: this.workspaceId
      }).then((res) => {
        if (JSON.stringify(res.data.data) === '{}') {
          this.videoResult = {}
          this.videoTaskId = ''
          this.videoStatus = ''
        } else {
          this.videoResult = res.data.data
          this.videoTaskId = res.data.data.id
          this.videoStatus = res.data.data.status
          // 重新赋值
          if (!this.form.video_name) {
            this.form.video_name = this.videoResult.video_name
            this.form.videoframe_parameters = Number(this.videoResult.videoframe_parameters)
            const videoItem = this.vedioList.filter(item => item.file_paths.filename === this.videoResult.video_name)[0]
            this.form.videoItem = videoItem
            this.changeVedioSource()
          }
          // 若当前增强未完成，就定时刷新状态
          clearInterval(this.videoTimer)
          this.videoTimer = null
          // 这三种状态不需要轮询
          if (this.videoStatus !== 'FAILED' && this.videoStatus !== 'SUCCESS' && this.videoStatus !== 'READY') {
            // 未完成
            this.videoTimer = setInterval(() => {
              this.getVideoTaskStatus()
            }, 5000)
          }
        }
      })
    },
    // 查看视频结果
    checkResult() {
      this.page = 1
      this.totalPage = 1
      this.imageList = []
      this.isVideoResultPage = !this.isVideoResultPage
      // 如果是增强列表页
      if (this.isVideoResultPage) {
        clearInterval(this.videoTimer)
        this.videoTimer = null
        this.getVideoTaskStatus()
        this.getVideoImageList()
      } else {
        // 不获取列表只获取状态
        clearInterval(this.videoListTimer)
        this.videoListTimer = null
      }
    },
    // 获取视频抽帧后的图片
    getVideoImageList() {
      const params = {
        page: this.page,
        limit: this.limit
      }
      getVideoImageList(this.spaceId, this.videoTaskId, params).then((res) => {
        this.imageList = res.data.data
        this.totalPage = res.data.total_page
        // 若当前抽帧未完成，就定时刷新列表
        clearInterval(this.videoListTimer)
        this.videoListTimer = null
        // 运行中状态需要轮询获取列表
        if (this.videoStatus === 'RUNNING') {
          // 未完成
          this.videoListTimer = setInterval(() => {
            this.getVideoImageList()
          }, 5000)
        }
      })
    },
    // 更新任务状态
    operateTask(status, msg) {
      updateTask(this.spaceId, this.videoTaskId, { status }).then((res) => {
        this.$message({
          message: `${msg}${this.$t('engineering.success')}！`,
          type: 'success'
        })
        // 重新获取状态
        this.getVideoTaskStatus()
      })
    },
    // 删除视频抽帧任务
    clearTask() {
      this.clearLoading = true
      deleteVideoTask(this.spaceId, this.videoTaskId).then((res) => {
        this.$message({
          message: this.$t('engineering.clearSuccess'),
          type: 'success'
        })
        // 返回列表页
        this.checkResult()
        // 重新获取状态
        this.getVideoTaskStatus()
      }).finally(() => {
        this.clearLoading = false
      })
    },
    // 迁移抽帧结果
    removeVideoResult() {
      this.submitLoading = true
      removeVideoResult(this.spaceId, this.videoTaskId, {
        data_workspace_id: this.workspaceId
      }).then((res) => {
        this.$message({
          message: this.$t('engineering.moveSuccess'),
          type: 'success'
        })
        // 返回列表页
        this.checkResult()
        // 重新获取状态
        this.getVideoTaskStatus()
      }).finally(() => {
        this.submitLoading = false
      })
    },
    // 上一页
    async previousPage() {
      // 边界判断
      if (this.page === 1) {
        // this.page = 1
        this.$message({
          showClose: true,
          message: this.$t('engineering.isFirstPage'),
          type: 'warning'
        })
        return
      } else {
        this.page -= 1
        this.getVideoImageList()
      }
    },
    // 下一页
    async nextPage() {
      // 边界判断
      if (this.page === this.totalPage) {
        this.$message({
          showClose: true,
          message: this.$t('engineering.isLastPage'),
          type: 'warning'
        })
        return
      } else {
        this.page += 1
        this.getVideoImageList()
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
        this.getVideoImageList()
      } else {
        this.$message({
          showClose: true,
          message: this.$t('engineering.numRule'),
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
