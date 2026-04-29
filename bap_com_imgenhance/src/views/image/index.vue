<!--
 * @Description: 图像增强
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-04 15:40:42
 * @LastEditors: lym
 * @LastEditTime: 2024-08-23 14:50:32
-->
<template>
  <div class="image-enhanced-container">
    <div class="top_attribute_box">
      <div class="skip_box">
        <div class="handle_box">
          <el-button type="info" size="mini" @click="previousImg()">{{ $t('common.prev') }}</el-button>
          <div class="number_div">
            <div class="number_box">
              <p class="current">{{ currentIndex }} /&nbsp;</p>
              <p class="total">{{ total }}</p>
            </div>
            {{ $t('common.jump') }}&nbsp;&nbsp;
            <input v-model="skipNumber" class="input_skip input_color el-input__inner" @keyup="replaceSkipNumber($event)">
            <span>&nbsp;&nbsp;{{ $t('common.sheet') }}</span>
          </div>
          <el-button type="info" size="mini" @click="nextImg()">{{ $t('common.next') }}</el-button>
        </div>
      </div>
      <!-- <div class="progress">
        <el-progress :text-inside="true" :stroke-width="20" :percentage="getPercentage"></el-progress>
      </div> -->
      <!-- <div class="project_info" @click="openProjectInfo">任务信息</div> -->
      <!-- <div v-show="projectInfoStatus" class="project_popup" :style="{width: `calc(100% - ${maxWidth -2}px)`}">
        <div class="address">
          <div class="path">
            <p class="title">项目名称:</p>
            <input v-model="imageInfo.name" class="url yellow" type="text" readonly="readonly">
          </div>
          <div class="path">
            <p class="title">数据来源地址:</p>
            <input v-model="imageInfo.source_path" class="url pink" type="text" readonly="readonly">
          </div>
          <div class="path">
            <p class="title">数据输出地址:</p>
            <input v-model="imageInfo.destination_path" class="url blue" type="text" readonly="readonly">
          </div>
        </div>
      </div> -->
    </div>
    <div v-loading="loading" class="content_box">
      <!-- 画板 -->
      <div class="center_canvas_box" :style="{'width': `${maxWidth}px`,'height': `${maxHeight}px`}">
        <canvas id="canvas_d" v-drag></canvas>
        <!-- 隐匿canvas 供保存使用 -->
        <canvas id="canvas_none" class="canvas_none"></canvas>
      </div>
      <div class="left_position_box" :style="{width: `calc(100% - ${maxWidth}px)`,'height': `${maxHeight}px`}">
        <div class="histogram_box">
          <canvas id="canvas_histogram"></canvas>
        </div>
        <div class="title">{{ $t('common.operatorBar') }}</div>
        <div class="record_box" :style="{'height': `${maxHeight - 148}px`}">
          <div class="block">
            <span class="c_span">{{ $t('common.color') }}</span>
            <div class="el-input--mini el-input c_input">
              <input v-model.lazy.number="hue" :disabled="!isCanOperate" type="number" :placeholder="0" :minlength="1" class="el-input__inner" max="100" min="0" @blur="NumberNoZero($event,'hue')" @change="initCanvas">
            </div>
            <div class="c_div">
              <el-slider v-model="hue" :disabled="!isCanOperate" @change="initCanvas"></el-slider>
            </div>
          </div>
          <div class="block">
            <span class="c_span">{{ $t('common.contrast') }}</span>
            <div class="el-input--mini el-input c_input">
              <input v-model.lazy.number="contrast" :disabled="!isCanOperate" type="number" :placeholder="0" :minlength="1" class="el-input__inner" max="100" min="-100" @blur="NumberNoZero($event,'contrast')" @change="initCanvas">
            </div>
            <div class="c_div">
              <el-slider v-model="contrast" :disabled="!isCanOperate" :min="-100" @change="initCanvas"></el-slider>
            </div>
          </div>
          <div class="block">
            <span class="c_span">{{ $t('common.brightness') }}</span>
            <div class="el-input--mini el-input c_input">
              <input v-model.lazy.number="brightness" :disabled="!isCanOperate" type="number" :placeholder="0" :minlength="1" class="el-input__inner" max="100" min="-100" @blur="NumberNoZero($event,'brightness')" @change="initCanvas">
            </div>
            <div class="c_div">
              <el-slider v-model="brightness" :disabled="!isCanOperate" :min="-100" @change="initCanvas"></el-slider>
            </div>
          </div>
          <div class="block">
            <span class="c_span">{{ $t('common.saturation') }}</span>
            <div class="el-input--mini el-input c_input">
              <input v-model.lazy.number="saturation" :disabled="!isCanOperate" type="number" :placeholder="0" :minlength="1" class="el-input__inner" max="100" min="-100" @blur="NumberNoZero($event,'saturation')" @change="initCanvas">
            </div>
            <div class="c_div satColor">
              <el-slider v-model="saturation" :disabled="!isCanOperate" :min="-100" @change="initCanvas"></el-slider>
            </div>
          </div>
          <div class="block">
            <span class="c_span" style="font-size: 12px">{{ $t('common.vibrance') }}</span>
            <div class="el-input--mini el-input c_input">
              <input v-model.lazy.number="vibrance" :disabled="!isCanOperate" type="number" :placeholder="0" :minlength="1" class="el-input__inner" max="100" min="-100" @blur="NumberNoZero($event,'vibrance')" @change="initCanvas">
            </div>
            <div class="c_div satColor">
              <el-slider v-model="vibrance" :disabled="!isCanOperate" :min="-100" @change="initCanvas"></el-slider>
            </div>
          </div>
          <div class="block">
            <span class="c_span">{{ $t('common.sharpen') }}</span>
            <div class="el-input--mini el-input c_input">
              <input v-model.lazy.number="sharpen" :disabled="!isCanOperate" type="number" :placeholder="0" :minlength="1" class="el-input__inner" max="100" min="0" @blur="NumberNoZero($event,'sharpen')" @change="initCanvas">
            </div>
            <div class="c_div">
              <el-slider v-model="sharpen" :disabled="!isCanOperate" @change="initCanvas"></el-slider>
            </div>
          </div>
          <div class="block">
            <el-tooltip placement="top">
              <span class="c_span">{{ $t('common.enhance') }}</span>
            </el-tooltip>
            <div class="c_div_button">
              <el-button :disabled="!isCanOperate" size="mini" plain class="caman_button" @click="autoEnhance">{{ $t('common.autoenhance') }}</el-button>
            </div>
          </div>
          <div class="block">
            <el-tooltip placement="top">
              <div slot="content">{{ $t('common.tips1') }}<br>{{ $t('common.tips2') }}</div>
              <span class="c_span">{{ $t('common.gray') }}</span>
            </el-tooltip>
            <div class="c_div_button">
              <el-button :disabled="!isCanOperate" size="mini" plain class="caman_button" @click="adjustGrey">{{ $t('common.autogray') }}</el-button>
            </div>
          </div>
          <!-- <div class="block">
            <span class="c_span">还原</span>
            <div class="c_div_button">
              <el-button :disabled="!isCanOperate" size="mini" plain class="caman_button" @click="revert">一键还原</el-button>
            </div>
          </div> -->
          <div class="params_import">
            <p class="import_title">{{ $t('common.reset') }}
              <el-tooltip placement="top" effect="dark">
                <div slot="content" v-html="resetMsg"></div>
                <i class="el-icon-warning-outline"></i>
              </el-tooltip></p>
            <div class="import_btn">
              <el-button size="mini" :disabled="!isCanOperate" @click="revert">{{ $t('common.revert') }}</el-button>
              <el-button size="mini" :disabled="!isCanOperate" @click="resetToOrigin">{{ $t('common.resetToOrigin') }}</el-button>
            </div>
          </div>
          <div class="params_import">
            <p class="import_title">{{ $t('common.reuse') }} <el-tooltip placement="top" effect="dark">
              <div slot="content" v-html="reuseMsg"></div>
              <i class="el-icon-warning-outline"></i>
            </el-tooltip></p>
            <div class="import_btn">
              <el-button size="mini" :disabled="!isCanOperate" @click="toCopy">{{ $t('common.copy') }}</el-button>
              <el-button size="mini" :disabled="!isCanOperate" @click="toPaste">{{ $t('common.paste') }}</el-button>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="top_attribute_box bottom_attr_box" style="height:41px">
      <div class="c_scale">
        <div class="c_div">
          <el-slider v-model="vScaleValue" :step="10" :min="5" :max="400" :debounce="2000" :show-input-controls="true" input-size="mini" show-input @change="changeScale()"></el-slider>
        </div>
      </div>
      <div class="button_box">
        <el-button size="mini" type="info" :disabled="!isCanOperate" class="save_button" @click="saveImage">{{ $t('common.save') }}</el-button>
      </div>
    </div>
  </div>
</template>
<script>
import {
  save,
  getWorkspaceImageList,
  getFileDetail,
  getAnnotationImageList,
  resetImage
} from '@/api/image.service'
import cv from '@techstark/opencv-js'
import { convertBase64UrlToBlob } from '@/utils'
import { _localStorage } from '@/plugins/storage'

export default {
  name: 'ImageTask',
  directives: {
    drag: (el, bindings) => {
      el.onmousedown = function(e) {
        const disx = e.pageX - el.offsetLeft
        const disy = e.pageY - el.offsetTop
        document.onmousemove = function(e) {
          el.style.left = e.pageX - disx + 'px'
          el.style.top = e.pageY - disy + 'px'
        }
        document.onmouseup = function() {
          document.onmousemove = document.onmouseup = null
        }
      }
    }
  },
  data() {
    return {
      imageInfo: {},
      currentIndex: 0, // 当前图片的index
      localPath: '',
      imgUrl: '',
      img: {},
      percentage: 0,
      imgWidth: 0, // 图片的真实宽度
      imgHeight: 0,
      width: 0, // 用户画出框的宽度
      height: 0,
      scale: 1, // 图片缩放比例（当图片大于最大宽度和高度时需要缩放）
      scaleValue: 100,
      vScaleValue: 100,
      maxWidth: 600, // 图片最大宽度（即外层div宽度）
      maxHeight: 500,
      edited: false, // 是否编辑过,目前没用到后面，先占位
      loading: false,
      canvasReload: true, // camanjs reload有点问题
      imgData: '',
      skipNumber: '', // 跳转数量
      projectInfoStatus: false,
      // 色调
      hue: 0,
      // 对比度
      contrast: 0,
      // 自然饱和度
      vibrance: 0,
      // 锐化
      sharpen: 0,
      // 亮度
      brightness: 0,
      // 饱和度
      saturation: 0,
      // 曝光
      exposure: 0,
      spaceId: _localStorage.space_id,
      annotaionId: _localStorage.annotation_id,
      workspaceId: _localStorage.workspace_id,
      taskType: _localStorage.task_type,
      file: JSON.parse(_localStorage.file),
      origin: _localStorage.origin,
      // 新加
      imageList: [], // 所有图片列表
      total: 0, // 总张数
      fileDetail: {}, // 当前图片文件详情
      resetMsg: this.$t('common.resetMsg'),
      reuseMsg: this.$t('common.reuseMsg'),
      isReset: false, // 是否复位了图片
      imgCheck: {}, // 需要操作的图片列表
      preLoadStart: 0, //  预加载的图片开始index
      preLoadLength: 5, // 预加载的图片个数
      preLoadEnd: 0 //  预加载的图片开始end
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
    }
  },
  watch: {
    scaleValue(val, oldVal) {
      if (val !== oldVal) {
        this.scale = val / 100
      }
    }
  },
  created() {
    // 自适应
    this.dynamicsizes()
    // 图像信息
    this.getFileDetail()
    // 获取图片列表
    this.taskType === 'workspace' ? this.getWorkspaceImageList() : this.getAnnotationImageList()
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
    getWorkspaceImageList() {
      getWorkspaceImageList(this.spaceId, this.workspaceId, 'image').then((res) => {
        this.imageList = res.data.data.map(item => ({
          name: item.file_name
        }))
        // 总数量
        this.total = this.imageList.length
        // 当前图片
        this.currentIndex = this.imageList.findIndex(item => item.name === this.file.name) + 1
        // 预载图片
        this.preLoadStart = this.currentIndex > 2 ? this.currentIndex - 3 : 0
        this.preLoadEnd = this.currentIndex === 1
          ? this.preLoadStart + this.preLoadLength > this.imageList.length ? this.imageList.length : this.preLoadStart + this.preLoadLength
          : this.currentIndex + 3 > this.imageList.length ? this.imageList.length : this.currentIndex + 3
        this.preLoadImage()
      })
    },
    // 获取标注任务所有图片列表
    getAnnotationImageList() {
      getAnnotationImageList(this.spaceId, this.annotaionId).then((res) => {
        this.imageList = res.data.data
        // 总数量
        this.total = this.imageList.length
        // 当前图片
        this.currentIndex = this.imageList.findIndex(item => item.name === this.file.name) + 1
        // 预载图片
        this.preLoadStart = this.currentIndex > 2 ? this.currentIndex - 3 : 0
        this.preLoadEnd = this.currentIndex === 1
          ? this.preLoadStart + this.preLoadLength > this.imageList.length ? this.imageList.length : this.preLoadStart + this.preLoadLength
          : this.currentIndex + 3 > this.imageList.length ? this.imageList.length : this.currentIndex + 3
        this.preLoadImage()
      })
    },
    preLoadImage() {
      // console.log('获取', this.preLoadStart, this.preLoadEnd)
      // 如果全部加载完毕
      if (this.preLoadStart === this.preLoadEnd) {
        return
      }
      // 初始化image对象
      // 遍历数组的路径，预加载到客户端
      for (let i = this.preLoadStart; i < this.preLoadEnd; i++) {
        if (this.imageList[i].name) {
          getFileDetail(this.spaceId, this.workspaceId, this.imageList[i].name).then((res) => {
            this.imgCheck[i] = new Image()
            this.imgCheck[i].crossOrigin = ''
            this.imgCheck[i].src = this.calcImageUrl(res.data.data)
            this.imgCheck[i].detail = res.data.data
          })
        }
      }
      // console.log('获取imgCheck', this.imgCheck)
    },
    // 用于保存后重置为最新的增强后的效果
    resetImageUrl() {
      getFileDetail(this.spaceId, this.workspaceId, this.file.name).then((res) => {
        this.imgCheck[this.currentIndex - 1] = new Image()
        this.imgCheck[this.currentIndex - 1].crossOrigin = ''
        this.imgCheck[this.currentIndex - 1].src = this.calcImageUrl(res.data.data)
        this.imgCheck[this.currentIndex - 1].detail = res.data.data
      })
    },
    // 获取当前文件详情
    getFileDetail() {
      getFileDetail(this.spaceId, this.workspaceId, this.file.name).then((res) => {
        this.fileDetail = res.data.data
        this.imgUrl = this.calcImageUrl(res.data.data)
        // console.log(this.fileDetail.file_paths.enhancement_url, this.fileDetail.file_paths.file_url)
        this.revertData()
        this.$nextTick(() => {
          this.firstInitCanvas(false)
        })
      })
    },
    // 计算图片地址
    calcImageUrl(fileDetail) {
      let imgUrl = ''
      const tempUrl = fileDetail.file_paths.enhancement_url ? fileDetail.file_paths.enhancement_url : fileDetail.file_paths.file_url
      if (window.location.hostname === 'localhost') {
        const api = 'http://10.70.12.140:31153'
        // enhancement_url
        imgUrl = `${api}${tempUrl}`
      } else {
        // enhancement_url
        imgUrl = `${this.origin}${tempUrl}`
      }
      return imgUrl
    },
    NumberNoZero(e, x) {
      if (this[x] === '') {
        this[x] = Number(e.target.min)
      } else {
        this[x] = Number(this[x])
      }
    },
    // 第一次加载，后续使用缓存的加载
    firstInitCanvas(adjustFlag = true) {
      this.loading = true
      const canvas = document.getElementById('canvas_d')
      const c = canvas.getContext('2d')
      // 声明一个img对象
      const img = new Image()
      // 接入真实环境后处理
      img.src = this.imgUrl
      const that = this
      // 图片加载完成后设定canvas大小并调用drawImage()方法
      img.onload = () => {
        img.crossOrigin = ''
        img.onload = function() {
          that.imgWidth = img.width
          that.imgHeight = img.height
          that.transformImgSize(that.imgWidth, that.imgHeight)
          canvas.width = that.imgWidth / that.scale
          canvas.height = that.imgHeight / that.scale
          // c.imageSmoothingEnabled = false // 抗锯齿
          // c.clearRect(0, 0, canvas.width, canvas.height)
          c.drawImage(img, 0, 0, canvas.width, canvas.height)
          that.loading = false
          // if (adjustFlag) {
          //   that.enhanceImg()
          //   that.isReset = false // 复位后再增强相当于没复位
          // }
          // that.changeScale()
          // 绘制直方图
          that.histogram()
        }
      }
    },
    // 初始化canvas和相关事件 adjustFlag是否需要进行调整
    initCanvas(adjustFlag = true) {
      // this.loading = true
      const canvas = document.getElementById('canvas_d')
      const c = canvas.getContext('2d')
      // 声明一个img对象
      const img = this.imgCheck[this.currentIndex - 1]
      this.fileDetail = img.detail
      // 图片加载完成后设定canvas大小并调用drawImage()方法
      this.imgWidth = img.width
      this.imgHeight = img.height
      this.transformImgSize(this.imgWidth, this.imgHeight)
      canvas.width = this.imgWidth / this.scale
      canvas.height = this.imgHeight / this.scale
      c.drawImage(img, 0, 0, canvas.width, canvas.height)
      if (adjustFlag) {
        this.enhanceImg()
        this.isReset = false // 复位后再增强相当于没复位
      }
      this.changeScale()
      // 绘制直方图
      this.histogram()
    },
    // 调整导入图片的大小
    transformImgSize(width, height) {
      if (width >= this.maxWidth && height >= this.maxHeight) {
        const scaleX = width / this.maxWidth
        const scaleY = height / this.maxHeight
        this.scale = scaleX > scaleY ? scaleX : scaleY
      } else if (width >= this.maxWidth && height < this.maxHeight) {
        this.scale = width / this.maxWidth
      } else if (height >= this.maxHeight && width < this.maxWidth) {
        this.scale = height / this.maxHeight
      } else if (width < this.maxWidth && height < this.maxHeight) {
        const scaleX = width / this.maxWidth
        const scaleY = height / this.maxHeight
        this.scale = scaleX > scaleY ? scaleX : scaleY
      }
      this.scaleValue = this.scale * 100
    },
    revertData() {
      this.hue = 0
      this.contrast = 0
      this.vibrance = 0
      this.sharpen = 0
      this.brightness = 0
      this.saturation = 0
      this.edited = false
      this.vScaleValue = 100
    },
    // 撤销增强
    revert() {
      this.revertData()
      this.initCanvas(false)
    },
    // 复位到原始图片
    resetToOrigin() {
      this.imgUrl = this.fileDetail.file_paths.file_url
      this.isReset = true
      this.revertData()
      this.firstInitCanvas(false)
    },
    async saveImage() {
      this.loading = true
      // 如果执行了复位操作
      if (this.isReset) {
        const params = {
          file_name: this.file.name
        }
        await resetImage(this.spaceId, this.workspaceId, params)
        // 重置image
        this.resetImageUrl()
        this.loading = false
        return
      }
      // 恢复原图大小
      const src = cv.imread('canvas_d')
      const result = new cv.Mat()
      const dsize = new cv.Size(this.imgWidth, this.imgHeight)
      cv.resize(src, result, dsize, 0, 0, cv.INTER_AREA)
      cv.imshow('canvas_none', result)
      // 进行保存
      var canvas = document.getElementById('canvas_none')
      const img = convertBase64UrlToBlob(canvas.toDataURL())
      const formData = new FormData()
      formData.append('file', img)
      try {
        await save(this.spaceId, this.workspaceId, this.file.name, formData)
        // const info = await getTaskDetail(this.spaceId, this.taskId)
        // 重置image
        this.resetImageUrl()
        this.loading = false
        // console.log(11, info, info.data.enhanced)
        // this.imageInfo.enhanced = info.data.enhanced
      } catch (error) {
        this.loading = false
        this.$message({
          showClose: true,
          message: this.$t('common.saveFailed'),
          type: 'error'
        })
      }
    },
    // 上一页
    async previousImg() {
      this.isReset = false
      // 边界判断
      if (this.currentIndex === 1) {
        this.currentIndex = 1
        this.$message({
          showClose: true,
          message: this.$t('common.isFirst'),
          type: 'warning'
        })
      } else {
        this.currentIndex -= 1
        // _localStorage保存一份，供共享使用
        const currentFile = this.imageList[this.currentIndex - 1]
        this.file = currentFile
        _localStorage.file = JSON.stringify(currentFile)
        // this.getFileDetail()
        // 数据重置
        this.revertData()
        this.$nextTick(() => {
          this.initCanvas(false)
        })
        // 如果达到了已缓存图片的边界，则再重新获取
        const keys = Object.keys(this.imgCheck)
        // console.log('keys', keys)
        if (!keys.includes(String(this.currentIndex - 3))) {
          // console.log('上一张获取新的数据')
          this.preLoadEnd = this.currentIndex - 2 < 0 ? 0 : this.currentIndex - 2
          this.preLoadStart = this.currentIndex - 2 - this.preLoadLength < 0 ? 0 : this.currentIndex - 2 - this.preLoadLength
          this.preLoadImage()
        }
      }
    },
    // 下一张
    async nextImg() {
      this.isReset = false
      // 边界判断
      if (this.currentIndex === this.imageList.length) {
        this.$message({
          showClose: true,
          message: this.$t('common.isLast'),
          type: 'warning'
        })
      } else {
        this.currentIndex += 1
        const currentFile = this.imageList[this.currentIndex - 1]
        this.file = currentFile
        // _localStorage保存一份，供共享使用
        _localStorage.file = JSON.stringify(currentFile)
        // this.getFileDetail()
        // 数据重置
        this.revertData()
        this.$nextTick(() => {
          this.initCanvas(false)
        })
        // 如果达到了已缓存图片的边界，则再重新获取
        const keys = Object.keys(this.imgCheck)
        // console.log('key', keys)
        if (!keys.includes(String(this.currentIndex + 1))) {
          // console.log('下一张获取新的数据')
          this.preLoadStart = this.currentIndex + 1
          this.preLoadEnd = this.preLoadStart + this.preLoadLength > this.imageList.length ? this.imageList.length : this.preLoadStart + this.preLoadLength
          this.preLoadImage()
        }
      }
    },
    // 过滤跳转数据
    replaceSkipNumber(e) {
      this.skipNumber = this.skipNumber.replace(/[^\d]/g, '')
      if (e.code === 'Enter') {
        this.skipPageNumber()
      }
    },
    // 跳转到xx页
    skipPageNumber() {
      this.collectStatus = false
      if (Number(this.skipNumber) > 0 && Number(this.skipNumber) <= Number(this.imageList.length)) {
        this.currentIndex = Number(this.skipNumber)
        const currentFile = this.imageList[this.currentIndex - 1]
        this.file = currentFile
        // _localStorage保存一份
        _localStorage.file = JSON.stringify(currentFile)
        this.getFileDetail()
        // 预载图片
        this.preLoadStart = this.currentIndex > 2 ? this.currentIndex - 3 : 0
        this.preLoadEnd = this.currentIndex === 1
          ? this.preLoadStart + this.preLoadLength > this.imageList.length ? this.imageList.length : this.preLoadStart + this.preLoadLength
          : this.currentIndex + 3 > this.imageList.length ? this.imageList.length : this.currentIndex + 3
        // console.log('start-end', this.preLoadStart, this.preLoadEnd)
        this.preLoadImage()
      } else {
        this.$message({
          showClose: true,
          message: this.$t('common.pageLimit'),
          type: 'warning'
        })
      }
    },
    // 图像增强，统一处理方法
    enhanceImg() {
      this.adjustHue()
      this.adjustContrast()
      this.adjustBrightness()
      this.adjustSaturation()
      this.adjustVibrance()
      this.adjustSharpen()
      // this.changeScale()
    },
    // 更改缩放
    changeScale() {
      const ratio = this.vScaleValue / 100
      const canvas = document.getElementById('canvas_d')
      canvas.style.left = '50%'
      canvas.style.top = '50%'
      canvas.style.transform = `translate(-50%, -50%) scale(${ratio})`
    },
    // 通道阈值限制
    adjustMinMax(num) {
      num < 0 ? num = 0 : null
      num > 255 ? num = 255 : null
      return num
    },
    // 绘制直方图
    histogram() {
      // const canvas = document.getElementById('canvas_d');
      // const ctx = canvas.getContext('2d');
      // const imgData = ctx.getImageData(0, 0, canvas.width, canvas.height);
      // const src = cv.matFromImageData(imgData);
      const src = cv.imread('canvas_d')
      cv.cvtColor(src, src, cv.COLOR_RGBA2GRAY, 0)
      const srcVec = new cv.MatVector()
      srcVec.push_back(src)
      const accumulate = true
      const channels = [0]
      const histSize = [256]
      const ranges = [0, 255]
      const hist = new cv.Mat()
      const mask = new cv.Mat()
      const color = new cv.Scalar(255, 255, 255)
      const scale = 2
      // You can try more different parameters
      cv.calcHist(srcVec, channels, mask, hist, histSize, ranges, accumulate)
      const result = cv.minMaxLoc(hist, mask)
      const max = result.maxVal
      const dst = new cv.Mat.zeros(src.rows, histSize[0] * scale, cv.CV_8UC3) // eslint-disable-line
      // draw histogram
      for (let i = 0; i < histSize[0]; i++) {
        const binVal = hist.data32F[i] * src.rows / max
        const point1 = new cv.Point(i * scale, src.rows - 1)
        const point2 = new cv.Point((i + 1) * scale - 1, src.rows - binVal)
        cv.rectangle(dst, point1, point2, color, cv.FILLED)
      }
      const ycrcb = new cv.Mat()
      const hisWidth = document.body.clientWidth - this.maxWidth - 80
      const dsize = new cv.Size(hisWidth, 117)
      cv.resize(dst, ycrcb, dsize, 0, 0, cv.INTER_AREA)
      cv.imshow('canvas_histogram', ycrcb)
      src.delete()
      dst.delete()
      srcVec.delete()
      mask.delete()
      hist.delete()
      ycrcb.delete()
    },
    // 图片自动增强
    autoEnhance() {
      // 彩色图
      const src = cv.imread('canvas_d')
      const ycrcb = new cv.Mat()
      cv.cvtColor(src, ycrcb, cv.COLOR_BGR2YCrCb)
      const rgbPlanes = new cv.MatVector()
      cv.split(ycrcb, rgbPlanes)
      // console.log(rgbPlanes, rgbPlanes.get(0))
      cv.equalizeHist(rgbPlanes.get(0), rgbPlanes.get(0))
      const result = new cv.Mat()
      cv.merge(rgbPlanes, ycrcb)
      cv.cvtColor(ycrcb, result, cv.COLOR_YCrCb2BGR)
      cv.imshow('canvas_d', result)
      // 绘制直方图
      this.histogram()
    },
    // 色调
    adjustHue() {
      if (!this.hue) {
        return
      }
      console.log('色调')
      const src = cv.imread('canvas_d')
      const dst = new cv.Mat()
      cv.cvtColor(src, dst, cv.COLOR_RGB2HSV)
      for (let i = dst.rows; i > 0; i--) {
        for (let j = dst.cols; j > 0; j--) {
          dst.ucharPtr(i, j)[0] = this.adjustMinMax(dst.ucharPtr(i, j)[0] + Math.abs(this.hue / 4))
        }
      }
      const result = new cv.Mat()
      cv.cvtColor(dst, result, cv.COLOR_HSV2RGB)
      cv.imshow('canvas_d', result)
    },
    // 对比度
    adjustContrast() {
      if (!this.contrast) {
        return
      }
      console.log('对比度')
      const src = cv.imread('canvas_d')
      let adjust = this.contrast
      adjust = Math.pow((adjust + 100) / 100, 2)
      for (let i = src.rows; i > 0; i--) {
        for (let j = src.cols; j > 0; j--) {
          let r = src.ucharPtr(i, j)[0]
          let g = src.ucharPtr(i, j)[1]
          let b = src.ucharPtr(i, j)[2]
          // Red channel
          r /= 255
          r -= 0.5
          r *= adjust
          r += 0.5
          r *= 255
          src.ucharPtr(i, j)[0] = this.adjustMinMax(r)
          // Green channel
          g /= 255
          g -= 0.5
          g *= adjust
          g += 0.5
          g *= 255
          src.ucharPtr(i, j)[1] = this.adjustMinMax(g)
          // Blue channel
          b /= 255
          b -= 0.5
          b *= adjust
          b += 0.5
          b *= 255
          src.ucharPtr(i, j)[2] = this.adjustMinMax(b)
        }
      }
      cv.imshow('canvas_d', src)
    },
    // 亮度
    adjustBrightness() {
      if (!this.brightness) {
        return
      }
      console.log('亮度')
      const src = cv.imread('canvas_d')
      let adjust = this.brightness
      adjust = Math.floor(255 * (adjust / 100))
      for (let i = src.rows; i > 0; i--) {
        for (let j = src.cols; j > 0; j--) {
          const r = src.ucharPtr(i, j)[0]
          const g = src.ucharPtr(i, j)[1]
          const b = src.ucharPtr(i, j)[2]
          src.ucharPtr(i, j)[0] = this.adjustMinMax(r + adjust)
          src.ucharPtr(i, j)[1] = this.adjustMinMax(g + adjust)
          src.ucharPtr(i, j)[2] = this.adjustMinMax(b + adjust)
        }
      }
      cv.imshow('canvas_d', src)
    },
    // 饱和度
    adjustSaturation() {
      if (!this.saturation) {
        return
      }
      console.log('饱和度')
      const src = cv.imread('canvas_d')
      const dst = new cv.Mat()
      cv.cvtColor(src, dst, cv.COLOR_RGB2HSV)
      const adjust = this.saturation
      for (let i = dst.rows; i > 0; i--) {
        for (let j = dst.cols; j > 0; j--) {
          dst.ucharPtr(i, j)[1] = this.adjustMinMax(dst.ucharPtr(i, j)[1] + adjust)
        }
      }
      const result = new cv.Mat()
      cv.cvtColor(dst, result, cv.COLOR_HSV2RGB)
      cv.imshow('canvas_d', result)
    },
    // 自饱和度
    adjustVibrance() {
      if (!this.vibrance) {
        return
      }
      console.log('自饱和度')
      const src = cv.imread('canvas_d')
      let adjust = this.vibrance
      adjust *= -1
      for (let i = src.rows; i > 0; i--) {
        for (let j = src.cols; j > 0; j--) {
          const r = src.ucharPtr(i, j)[0]
          const g = src.ucharPtr(i, j)[1]
          const b = src.ucharPtr(i, j)[2]
          const max = Math.max(r, g, b)
          const avg = (r + g + b) / 3
          const amt = ((Math.abs(max - avg) * 2 / 255) * adjust) / 100
          if (r !== max) {
            src.ucharPtr(i, j)[0] = this.adjustMinMax(r + (max - r) * amt)
          }
          if (g !== max) {
            src.ucharPtr(i, j)[1] = this.adjustMinMax(g + (max - g) * amt)
          }
          if (b !== max) {
            src.ucharPtr(i, j)[2] = this.adjustMinMax(b + (max - b) * amt)
          }
        }
      }
      cv.imshow('canvas_d', src)
    },
    // 锐化
    adjustSharpen() {
      if (!this.sharpen) {
        return
      }
      console.log('锐化')
      const src = cv.imread('canvas_d')
      const dst = new cv.Mat()
      let amt = this.sharpen
      amt /= 50
      const kdata = [0, -amt, 0, -amt, 4 * amt + 1, -amt, 0, -amt, 0]
      const M = cv.matFromArray(3, 3, cv.CV_32FC1, kdata)
      const anchor = new cv.Point(-1, -1)
      // You can try more different parameters
      cv.filter2D(src, dst, cv.CV_8U, M, anchor, 0, cv.BORDER_DEFAULT)
      cv.imshow('canvas_d', dst)
      src.delete()
      dst.delete()
      M.delete()
    },
    // 一键灰度
    adjustGrey() {
      // this.hue = 0;
      // this.contrast = 0;
      // this.vibrance = 0;
      // this.sharpen = 0;
      // this.brightness = 0;
      // this.saturation = 0;
      const src = cv.imread('canvas_d')
      const dst = new cv.Mat()
      cv.cvtColor(src, dst, cv.COLOR_RGBA2GRAY, 0)
      cv.imshow('canvas_d', dst)
      src.delete()
      dst.delete()
    },
    // 复制
    toCopy() {
      // 浏览器是否支持
      if (!document.execCommand) {
        this.$message({
          message: this.$t('common.browserTip'),
          type: 'warning'
        })
        return
      }
      const { hue, contrast, brightness, saturation, vibrance, sharpen } = this
      const jsonData = {
        // 色调
        hue,
        // 对比度
        contrast,
        // 亮度
        brightness,
        // 饱和度
        saturation,
        // 自然饱和度
        vibrance,
        // 锐化
        sharpen
      }
      const temptextArea = document.createElement('textarea')
      temptextArea.value = JSON.stringify(jsonData)
      // 保存一份到localstorage
      _localStorage.jsonData = JSON.stringify(jsonData)
      document.body.appendChild(temptextArea)
      // temptextArea.focus()会引起滑动问题
      temptextArea.select()
      temptextArea.setSelectionRange ? temptextArea.setSelectionRange(0, temptextArea.value.length) : temptextArea.select()
      const result = document.execCommand('copy')
      document.body.removeChild(temptextArea)
      // 关闭弹框
      this.$message({
        message: this.$t('common.copySuccess'),
        type: 'success'
      })
      return result
    },
    // 粘贴
    toPaste() {
      const JsonData = _localStorage.jsonData
      if (JsonData) {
        const origin = JSON.parse(JsonData)
        const fieldArr = [
          'hue',
          'contrast',
          'brightness',
          'saturation',
          'vibrance',
          'sharpen'
        ]
        fieldArr.forEach((field) => {
          this[field] = Number(origin[field])
        })
        // 按粘贴数据增强
        this.initCanvas()
      } else {
        this.$message({
          message: this.$t('common.copyTip'),
          type: 'error'
        })
      }
    }
  }
}

</script>
<style lang="scss" scoped>
@import './index.scss';
</style>
