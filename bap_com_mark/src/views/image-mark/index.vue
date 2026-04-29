<!--
 * @Description: 图像标注
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-06 15:08:05
 * @LastEditors: lym
 * @LastEditTime: 2024-08-22 17:19:59
-->
<template>
  <div class="manual-annotation-detail">
    <div class="detail-container">
      <div class="annotation-content" :style="{'width': `${maxWidth}px`}">
        <div class="annotation-check-box">
          <div class="annotation-operate">
            <el-button type="primary" size="mini" :disabled="canvasLoading" @click="checkHandler('up')">{{ $t('common.prev') }}</el-button>
            <p class="annotation-operate-number">{{ currentIndex }} /&nbsp;{{ total }}</p>
            <p class="annotation-operate-skip">{{ $t('common.jump') }}&nbsp;&nbsp;<input v-model="skipNumber" class="input-skip" @keyup="replaceSkipNumber($event)">&nbsp;&nbsp;{{ $t('common.sheet') }}</p>
            <el-button type="primary" size="mini" :disabled="canvasLoading" @click="checkHandler('down')">{{ $t('common.next') }}</el-button>
            <el-button type="primary" size="mini" :disabled="canvasLoading" @click="saveSign">{{ $t('common.save') }}</el-button>
          </div>
          <el-radio-group v-model="isPolygon" class="oper-btn" @change="jumpHint">
            <el-radio label="polygon" :disabled="!isCanOperate">{{ $t('common.polygon') }}</el-radio>
            <el-radio label="rectangle" :disabled="!isCanOperate">{{ $t('common.rect') }}</el-radio>
          </el-radio-group>
        </div>
        <div v-loading="canvasLoading" class="annotation-canvas-container" element-loading-background="rgba(0, 0, 0, 0.3)">
          <div class="annotation-canvas" :style="{'width': `${maxWidth}px`,'height': `${maxHeight}px`}">
            <!-- 画板 -->
            <canvas id="canvas" width="0" height="0"></canvas>
            <!-- 文本检测标签 -->
            <div v-if="isShowInputDialog" class="text-detect-container" :style="{'left': `${inputDialogLeft}px`,'top': `${inputDialogTop}px`}">
              <div class="text-detect-txt">
                {{ $t('common.inputTip') }}
                <i class="el-icon-close icon-close-item" @click="resetInputDialog"></i>
              </div>
              <el-form ref="inputForm" :model="inputForm" :rules="inputRules" label-width="110px" @submit.native.prevent>
                <el-form-item prop="textName">
                  <el-input v-model="inputForm.textName" auto-complete="off" size="small" @keyup.enter.native="confirmAnnotxt"></el-input>
                </el-form-item>
              </el-form>
            </div>
          </div>
        </div>
      </div>
      <div class="annotation-label" :style="{width: `calc(100% - ${maxWidth}px)`}">
        <div class="annotation-title">
          <p class="content-search-label">{{ $t('common.label') }}</p>
          <!-- 1.添加删除标签只有管理者可以进行操作 2. 文本检测不显示-->
          <div v-if="componentsType !== 'text_detect'" class="operate-btn">
            <el-button v-permission="!isCanManage" type="primary" size="mini" @click="createLabel">{{ $t('common.addLabel') }}</el-button>
            <el-button v-permission="!isCanManage" type="danger" size="mini" @click="deleteLabel">{{ $t('common.delLabel') }}</el-button>
          </div>
        </div>
        <div class="content-tags-search">
          <el-input v-model="tagValue" :placeholder="$t('common.labelTip')" prefix-icon="el-icon-search" size="small" @input="searchTag"></el-input>
          <div v-loading="tagsLoading" class="label-list-container" :style="{'height': `${maxHeight}px`}">
            <div class="list-container-scroll">
              <div v-for="item in annotationLabelListShow" :key="item" class="label-list-item">
                <div class="list-item-top">
                  <p class="label-name">
                    <el-radio v-if="componentsType !== 'text_detect'" v-model="labelChecked" :label="item" :disabled="!isCanOperate" @change="changeLabelSelected(item)"></el-radio>
                    <span class="label-tag-name">{{ item.name }}</span>
                  </p>
                  <p v-if="!noSign" class="label-expend" @click="operateExpend(item)">{{ $t('common.labelRecord') }}&nbsp;<i :class="item.expend ? 'el-icon-arrow-down' : 'el-icon-arrow-right'"></i></p>
                </div>
                <div v-show="item.expend" class="label-annotation-content">
                  <ul v-if="item.annotation_info.shapes.length" class="annotation-content-list">
                    <li v-for="(tagitem, index) in item.annotation_info.shapes" :key="index" class="item" :title="tagitem.points">
                      <span v-if="isCanOperate" class="del" @click="deletePoint(index,item.annotation_info.shapes,item.name)">x</span>
                      {{ index+1 }}:&nbsp;&nbsp;{{ tagitem.points }}
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <!-- 新建标签 -->
    <CreateLabel ref="labelDialog" :pic-id="pictureId" :annotation-id="annotationTaskId" @toGetTaskTagsList="getTag"></CreateLabel>
    <!-- 删除标签 -->
    <DeleteLabel ref="labelDelete" :tags-list="annotationLabelList" :annotation-id="annotationTaskId" @toGetTaskTagsList="getTag"></DeleteLabel>
  </div>
</template>
<script>
import CreateLabel from './components/create-label.vue'
import DeleteLabel from './components/delete-label.vue'
import { cloneDeep } from 'lodash'
import { _localStorage } from '@/plugins/storage'
// api
import {
  getInfo,
  getImgInfo,
  saveImgInfo,
  getImageList,
  getTag
} from '@/api/image.service'

/**
 * 文本检测text_detect： 先画框填标签
 * 图像分类： 直接选标签不画框
 * 图片检测： 选标签后画框
 */
export default {
  name: 'ManualAnnotation',
  components: {
    CreateLabel,
    DeleteLabel
  },
  data() {
    return {
      tagValue: '', // 标签栏标签
      labelChecked: false,
      annotationLabelList: [], // 保存用,所有的标签列表
      annotationLabelListShow: [], // 标签列表搜索后的结果,
      realAnnotationLabelList: [], // 真-标签列表
      labelList: [], // ??
      annotationChecked: {},
      pictureId: '', // 正在操作的图片的id
      pictureInfo: {}, // 图片信息
      isEdit: false, // 图片是否修改
      tagsLoading: false,
      canvasLoading: false, // canvasloading
      imageList: [],
      total: 0,
      spaceId: _localStorage.space_id,
      noSign: _localStorage.task_type === 'img_classification', // 图像分类
      origin: _localStorage.origin,
      // 之前逻辑
      annotationId: '',
      annotationInfo: {},
      fileId: '',
      currentIndex: '', // 当前图片的index
      localPath: '',
      imgUrl: '',
      percentage: 0,
      // imgUrl: require('./test.jpg'),
      imgWidth: 0, // 图片的真实宽度
      imgHeight: 0,
      width: 0, // 用户画出框的宽度
      height: 0,
      scale: 1, // 图片缩放比例（当图片大于最大宽度和高度时需要缩放）
      maxWidth: 880, // 图片最大宽度（即外层div宽度）
      maxHeight: 600,
      mouse: {
        originX: 0, // 鼠标点击时的坐标点
        originY: 0,
        endX: 0, // 鼠标松开时的坐标点
        endY: 0
      },
      drag: false, // 判断用户是否完成拖拽行为
      points: [], // 要传给后端的所有数据
      lineColor: 'rgb(255, 0, 0)', // 框的颜色,
      imgData: '',
      skipNumber: '', // 跳转数量
      projectInfoStatus: false,
      isPolygon: 'rectangle',
      datasetStatus: false,
      form: {
        name: '',
        description: '',
        data_type: 'unstructured',
        import_method: 'server',
        file_path: ''
      },
      rules: {
        name: [
          {
            required: true,
            message: this.$t('common.datasetTip'),
            trigger: 'blur'
          },
          { pattern: /^[a-z0-9-]+$/, message: this.$t('common.datasetRule') }
        ]
      },

      // 以下变量均属于画多边形框的变量
      polygonPoints: [],
      originX: '', // 多边形的第一个点的横坐标
      originY: '', // 多边形的第一个点的纵坐标
      startPointX: undefined,
      startPointY: undefined,
      endPointX: undefined,
      endPointY: undefined,
      isFinished: false, // 判断该多边形是否画完
      recognitionStatus: false,
      // 添加以及删除标签只有管理员可用
      isCanManage: JSON.parse(_localStorage.isCanManage),
      annotationTaskId: JSON.parse(_localStorage.annotationInfo).id, // 任务id，供标签栏使用，标签跟随任务
      componentsType: _localStorage.task_type, // 组件类型 文本检测、图片检测、图片分类
      isShowInputDialog: false, // 是否显示标签输入框
      inputForm: {
        textName: '' // 文本检测输入文字
      },
      inputDialogLeft: 0, // 文本检测弹窗left
      inputDialogTop: 0 // 文本检测弹窗top
      // isHaveDrawFinish: false , // 文本检测
    }
  },
  computed: {
    inputRules() {
      return {
        textName: [
          {
            required: true,
            message: this.$t('common.textRule'),
            trigger: 'blur'
          }
        ]
      }
    },
    // 是否是协作任务的成员
    isTeam() {
      return this.annotationInfo.manager !== _localStorage.userName && this.annotationInfo.workers && this.annotationInfo.workers.some(i => i.username === _localStorage.userName)
    },
    // 不知道怎么进来的陌生人
    isOther() {
      return this.annotationInfo.manager !== _localStorage.userName && this.annotationInfo.workers && this.annotationInfo.workers.every(i => i.username !== _localStorage.userName)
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
    }
  },
  watch: {
    labelChecked(v) {
      console.log(v, 99)
    }
  },
  created() {
    this.dynamicsizes()
    // 当前用户名
    this.annotationId = _localStorage.annotation_id
    // this.currentIndex = _localStorage.currentIndex
    this.fileId = _localStorage.file.id
    this.spaceId = _localStorage.space_id
  },
  async mounted() {
    await this.getImageList()
    // 获取标注信息
    // await this.getTag()
    this.getAnnotationInfo()
  },
  methods: {
    async getImageList() {
      const res = await getImageList(this.spaceId, this.annotationId)
      this.imageList = res.data.data || []
      this.total = this.imageList.length || 0
    },
    // 根据分辨率获取缩略图首屏数据
    dynamicsizes() {
      // 分辨率界限
      const screenBoundWidth = [801, 1025, 1281, 1367, 1441, 1601, 1681, 1921] // eslint-disable-line
      const screenBoundHeight = [601, 769, 801, 901, 1081, 1201]
      const indexWidth = screenBoundWidth.findIndex(item => item > document.body.clientWidth) // window.screen.width
      const indexHeight = screenBoundHeight.findIndex(item => item > document.body.clientHeight) // window.screen.height
      let maxWidth = 880
      let maxHeight = 600
      switch (indexWidth) {
        case 0:
          maxWidth = 420
          break
        case 1:
          maxWidth = 620
          break
        case 2:
          maxWidth = 800
          break
        case 3:
          maxWidth = 880
          break
        case 4:
          maxWidth = 960
          break
        case 5:
          maxWidth = 1100
          break
        case 6:
          maxWidth = 1120
          break
        case 7:
          maxWidth = 1300
          break
        default:
          maxWidth = 1400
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
    // label选择
    changeLabelSelected(item) {
      this.annotationChecked = item
    },
    operateExpend(item) {
      item.expend = !item.expend
    },
    // 标签添加
    createLabel() {
      this.$refs.labelDialog.show()
    },
    // 删除标签
    deleteLabel() {
      this.$refs.labelDelete.show()
    },
    // 查询标签
    async getTag() {
      const params = {
        annotation_file_id: this.fileId
      }
      this.tagsLoading = true
      try {
        const { data } = await getTag(this.spaceId, this.pictureInfo.annotation_task_id, params)
        this.tagsLoading = false
        const temp = []
        data.data.labels.forEach((tagItem) => {
          tagItem.expend = false
          if (!tagItem.annotation_info) {
            tagItem.annotation_info = {
              shapes: []
            }
          }
          this.annotationLabelList.forEach((item) => {
            if (item.name === tagItem.name && item.annotation_info.shapes.length > 0) {
              tagItem = cloneDeep(item)
            }
          })

          temp.push(tagItem)
        })
        this.tagValue = ''
        this.annotationLabelList = cloneDeep(temp)
        this.annotationLabelListShow = this.annotationLabelList
        if (this.noSign) {
          if (this.annotationLabelListShow[0].id) {
            this.labelChecked = this.annotationLabelListShow[0]
          }
        }
        // this.getPicAnnotation()
      } catch {
        this.tagsLoading = false
      }
    },
    // 标签列表
    searchTag(val) {
      this.tagValue = val
      this.annotationLabelListShow = val ? this.annotationLabelList.filter(item => item.name.includes(val)) : this.annotationLabelList
    },
    // 获取当前标注的相关信息
    getAnnotationInfo() {
      getInfo(this.spaceId, this.annotationId).then((res) => {
        this.annotationInfo = res.data.data
        // 收藏时不调用下面接口
        this.startAnnotation()
      })
    },

    // 初始化canvas和相关事件
    initCanvas() {
      var canvas = document.getElementById('canvas')
      var c = canvas.getContext('2d')
      // 声明一个img对象
      var img = new Image()
      img.src = this.imgUrl
      console.log('图片加载前')
      // 图片加载完成后设定canvas大小并调用drawImage()方法
      img.onload = () => {
        console.log('图片加载', img.complete)
        this.imgWidth = img.width
        this.imgHeight = img.height
        this.transformImgSize(this.imgWidth, this.imgHeight)
        canvas.width = this.imgWidth / this.scale
        canvas.height = this.imgHeight / this.scale
        c.drawImage(img, 0, 0, canvas.width, canvas.height)
        // 获取标注
        this.getPicAnnotation()
        this.canvasLoading = false
        console.log('初始化绘制')
      }
      img.onerror = () => {
        console.log('图片加载失败')
        this.canvasLoading = false
      }

      // 鼠标点击事件
      canvas.onmousedown = (event) => {
        // 图像分类不需要画框标注
        if (this.noSign || !this.isCanOperate) return
        // 文本检测为先画框再画标签
        if (!this.labelChecked && this.componentsType !== 'text_detect') {
          this.$message({
            showClose: true,
            message: this.$t('common.labelRule'),
            type: 'error'
          })
          return
        }
        // 文本检测，矩形弹框初始化
        if (this.componentsType === 'text_detect' && this.isPolygon === 'rectangle') {
          this.resetInputDialog()
        }
        // 文本检测多边形，如果有画完但是没确定的框，再重新画框时候，先进行初始化操作
        if (this.componentsType === 'text_detect' && this.isPolygon === 'polygon' && this.isFinished) {
          this.resetInputDialog()
        }
        if (this.isPolygon === 'rectangle') {
          // 初始化宽度和高度
          this.width = 0
          this.height = 0
          this.mouse.originX = event.offsetX
          this.mouse.originY = event.offsetY
          this.drag = true
        } else {
          // 用户选择多边形画框
          if (this.isFinished) {
            this.endPointX = undefined
            this.endPointY = undefined
            this.polygonPoints = []
          } else {
            this.endPointX = this.startPointX
            this.endPointY = this.startPointY
          }

          // 如果最后一个点和第一个点很近（即用户想让它们重合），则让最后一个点的坐标等于第一个点的坐标
          if (Math.abs(this.originX - event.offsetX) < 5 && Math.abs(this.originY - event.offsetY) < 5) {
            this.startPointX = this.originX
            this.startPointY = this.originY
            this.isFinished = true
            // 如果先选择标签再进行标注 非文本检测
            if (this.annotationChecked.name) {
              // 非文本检测 记录标签
              this.recordPolygonData()
              // 画label
              console.log('多边形点', this.polygonPoints)
              let polygonMinX = 99999999
              let polygonMaxX = 0
              let polygonMinY = 99999999
              let polygonMaxY = 0
              this.polygonPoints.forEach((item) => {
                item[0] < polygonMinX ? polygonMinX = item[0] : null
                item[0] > polygonMaxX ? polygonMaxX = item[0] : null
                item[1] < polygonMinY ? polygonMinY = item[1] : null
                item[1] > polygonMaxY ? polygonMaxY = item[1] : null
              })
              // 多边形绘制结束显示标签
              c.fillStyle = 'red'
              c.font = '14px sans-serif'
              c.fillText(this.annotationChecked.name, polygonMinX, polygonMinY + (polygonMaxY - polygonMinY) / 2)
            }
          } else {
            this.startPointX = event.offsetX
            this.startPointY = event.offsetY
            this.isFinished = false
            this.polygonPoints.push([this.startPointX, this.startPointY])
          }
          // 记录第一个点的横纵坐标
          if (!this.endPointX) {
            this.originX = event.offsetX
            this.originY = event.offsetY
          }

          this.drawCircle(this.startPointX, this.startPointY, 2)
          this.drawLine(this.startPointX, this.startPointY, this.endPointX, this.endPointY)
        }
      }

      // 鼠标拖动事件
      canvas.onmousemove = (event) => {
        if (this.drag) {
          this.mouse.endX = event.offsetX
          this.mouse.endY = event.offsetY
          this.width = this.mouse.endX - this.mouse.originX
          this.height = this.mouse.endY - this.mouse.originY
          c.clearRect(0, 0, img.width / this.scale, img.height / this.scale)
          c.drawImage(img, 0, 0, img.width / this.scale, img.height / this.scale)
          this.drawImg()
          this.drawRect(this.mouse.originX, this.mouse.originY, this.width, this.height)
        }
      }

      // 鼠标松开事件
      canvas.onmouseup = () => {
        if (this.noSign || !this.isCanOperate) return
        // 需先选择标签再进行绘制
        if (!this.labelChecked && this.componentsType !== 'text_detect') {
          return
        }
        this.drag = false
        if (this.isPolygon === 'rectangle') {
          // if语句防止用户不小心点击了图片就记录点坐标(仅当高于5像素点时记录)
          if (Math.abs(this.width) > 5 && Math.abs(this.height) > 5) {
            // 如果是文本检测
            if (this.componentsType === 'text_detect') {
              const maxX = this.mouse.originX > this.mouse.endX ? this.mouse.originX : this.mouse.endX
              const maxY = this.mouse.originY > this.mouse.endY ? this.mouse.originY : this.mouse.endY
              // 文本检测打开填写便签弹框
              const canvas = document.getElementById('canvas')
              this.inputDialogLeft = maxX + (this.maxWidth - canvas.width) / 2
              this.inputDialogTop = maxY - 50 - (this.maxHeight - canvas.height) / 2
              this.isShowInputDialog = true
            } else {
              this.recordData()
              this.drawImg()
            }
          } else {
            this.$message({
              showClose: true,
              message: this.$t('common.rectRule'),
              type: 'error'
            })
            this.drawImg()
          }
        }
        if (this.isPolygon === 'polygon') {
          // 如果是文本检测并画框完成
          if (this.componentsType === 'text_detect' && this.isFinished) {
            let polygonMaxX = 0
            let polygonMaxY = 0
            this.polygonPoints.forEach((item) => {
              item[0] > polygonMaxX ? polygonMaxX = item[0] : null
              item[1] > polygonMaxY ? polygonMaxY = item[1] : null
            })
            // 文本检测打开填写便签弹框
            const canvas = document.getElementById('canvas')
            this.inputDialogLeft = polygonMaxX + (this.maxWidth - canvas.width) / 2
            this.inputDialogTop = polygonMaxY - 50 - (this.maxHeight - canvas.height) / 2
            this.isShowInputDialog = true
          } else {
            // do nothing
          }
        }
      }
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
    },
    // 画框
    drawRect(x, y, width, height) {
      var c = document.getElementById('canvas').getContext('2d')
      c.strokeStyle = this.lineColor
      c.strokeRect(x, y, width, height)
    },

    // 画线 (目前用于“多边形画框功能中，连接两个点”这个功能)
    drawLine(startX, startY, endX, endY) {
      var c = document.getElementById('canvas').getContext('2d')
      c.beginPath()
      c.strokeStyle = 'red'
      c.moveTo(startX, startY)
      c.lineTo(endX, endY)
      c.stroke()
      c.closePath()
    },

    // 画圆 （目前用于“多边形画框功能中，点击后出现一个点”这个功能）
    drawCircle(x, y, r) {
      var c = document.getElementById('canvas').getContext('2d')
      c.beginPath()
      c.strokeStyle = 'red'
      c.arc(x, y, r, 0, 2 * Math.PI)
      c.fillStyle = 'red'
      c.fill()
      c.closePath()
    },
    // 根据已有点绘制打标图形
    drawImg() {
      var canvas = document.getElementById('canvas')
      var c = canvas.getContext('2d')
      // 声明一个img对象
      var img = new Image()
      img.src = this.imgUrl
      c.drawImage(img, 0, 0, img.width / this.scale, img.height / this.scale)

      // console.log('annotationLabelList', this.annotationLabelList)
      this.annotationLabelList.forEach((annotationItem) => {
        // 绘制
        annotationItem.annotation_info.shapes.forEach((shapeItem) => {
          let previousPointX = 0
          let previousPointY = 0
          const firstPointX = shapeItem.points[0][0]
          const firstPointY = shapeItem.points[0][1]
          // 多边形
          let polygonMinX = 99999999
          let polygonMaxX = 0
          let polygonMinY = 99999999
          let polygonMaxY = 0
          shapeItem.points.forEach((item) => {
            this.drawCircle(item[0], item[1], 2)
            if (previousPointX === 0) {
              previousPointX = item[0]
              previousPointY = item[1]
            } else {
              this.drawLine(item[0], item[1], previousPointX, previousPointY)
              previousPointX = item[0]
              previousPointY = item[1]
            }
            // 图形label位置计算
            item[0] < polygonMinX ? polygonMinX = item[0] : null
            item[0] > polygonMaxX ? polygonMaxX = item[0] : null
            item[1] < polygonMinY ? polygonMinY = item[1] : null
            item[1] > polygonMaxY ? polygonMaxY = item[1] : null
          })
          // 标签绘制
          c.fillStyle = 'red'
          c.font = '14px sans-serif'
          c.fillText(annotationItem.name, polygonMinX, polygonMinY + (polygonMaxY - polygonMinY) / 2)
          this.drawLine(previousPointX, previousPointY, firstPointX, firstPointY)
        })
      })
    },

    // 将相关数据存入points变量传给后端(矩形)
    recordData(name = '') { // 选择标签or文本检测自己输入标签
      this.isEdit = true
      const x1 = this.mouse.originX
      const y1 = this.mouse.originY
      const x2 = this.mouse.originX + this.width
      const y2 = this.mouse.originY
      const x3 = this.mouse.originX + this.width
      const y3 = this.mouse.originY + this.height
      const x4 = this.mouse.originX
      const y4 = this.mouse.originY + this.height

      const points = [
        [x1, y1],
        [x2, y2],
        [x3, y3],
        [x4, y4]
      ]

      const imageWidth = String(this.imgWidth)
      const imageHeight = String(this.imgHeight)

      const shapesItem = {
        points: points,
        line_color: [255, 0, 0],
        shape_text: '',
        shape_type: 'rectangle'

      }
      const property = {
        image_height: imageHeight,
        image_width: imageWidth
      }
      if (name) {
        const isExit = this.annotationLabelList.filter(annoItem => annoItem.name === name)
        if (isExit.length) {
          isExit[0].annotation_info.shapes.push(shapesItem)
        } else {
          const annoItem = {
            annotation_info: {
              shapes: [shapesItem]
            },
            name: name,
            expend: false,
            property: property
          }
          this.annotationLabelList.push(annoItem)
        }
      } else {
        this.annotationChecked.property = property
        this.annotationChecked.annotation_info.shapes.push(shapesItem)
      }
    },

    // 将相关数据存入points变量传给后端(多边形)
    recordPolygonData(name = '') { // 以此分辨是否为选择标签or输入标签
      console.log(111113333333)
      this.isEdit = true
      const points = this.polygonPoints

      const imageWidth = String(this.imgWidth)
      const imageHeight = String(this.imgHeight)

      const shapesItem = {
        points: points,
        line_color: [255, 0, 0],
        shape_text: '',
        shape_type: 'polygon'
      }
      const property = {
        image_height: imageHeight,
        image_width: imageWidth
      }
      if (name) {
        const isExit = this.annotationLabelList.filter(annoItem => annoItem.name === name)
        if (isExit.length) {
          isExit[0].annotation_info.shapes.push(shapesItem)
        } else {
          const annoItem = {
            annotation_info: {
              shapes: [shapesItem]
            },
            name: name,
            expend: false,
            property: property
          }
          this.annotationLabelList.push(annoItem)
        }
      } else {
        this.annotationChecked.property = property
        this.annotationChecked.annotation_info.shapes.push(shapesItem)
      }
    },

    // 重写points的结构, 转换成符合后端需求的格式。（此段代码可以优化 -> 与recordData/recordPolygonData方法合并）
    convertData() {
      const imageHeight = this.points[0].image_height
      const imageWidth = this.points[0].image_width
      const index = this.points[0].index
      const imagePath = this.points[0].image_path
      const lineColor = this.points[0].line_color

      // 因为图片可能缩放，要将坐标点根据scale参数转换成原图的坐标点
      const shapes = []
      this.points.forEach((element) => {
        const points = []
        if (this.scale !== 1) {
          element.shapes.points.forEach((item) => {
            // points.push([item[0] * this.scale, item[1] * this.scale]);
            points.push([
              Math.round(item[0] * this.scale),
              Math.round(item[1] * this.scale)
            ])
          })
          shapes.push({
            label: element.shapes.label,
            points: points,
            shape_type: element.shapes.shape_type
          })
        } else {
          shapes.push({
            label: element.shapes.label,
            points: element.shapes.points,
            shape_type: element.shapes.shape_type
          })
        }
      })

      const newData = {
        image_height: imageHeight,
        image_path: imagePath,
        image_width: imageWidth,
        index: index,
        line_color: lineColor,
        shapes: shapes
      }

      return newData
    },

    // 获取图片信息
    getImgInfo(index) {
      // 清除已记录的所有点
      this.points = []
      this.scale = 1
      this.isEdit = false
      const finds = this.imageList.findIndex(i => i.id === this.fileId)
      this.currentIndex = index || (finds === -1 ? 1 : finds + 1)
      console.log(this.imageList, this.currentIndex - 1, this.imageList[this.currentIndex - 1])
      this.fileId = this.imageList[this.currentIndex - 1] ? this.imageList[this.currentIndex - 1].id : ''
      const params = {
        annotation_file_id: this.fileId
      }
      this.canvasLoading = true
      getImgInfo(this.spaceId, this.annotationId, params).then(async (res) => {
        // 获取图片标签
        this.pictureInfo = res.data.data
        this.pictureId = res.data.data.id
        // _localStorage.file_id = this.fileId
        _localStorage.file = {
          id: this.pictureId,
          name: this.pictureInfo.name
        }
        // 本地暂时写死IP和Port
        // this.currentIndex = index
        const tempUrl = res.data.data.file_paths.enhancement_url ? res.data.data.file_paths.enhancement_url : res.data.data.file_paths.file_url
        if (window.location.hostname === 'localhost') {
          // const api = process.env.VUE_APP_API_ANNOTATION
          const api = 'http://10.70.12.140:31153'
          res.data.data.path = `${api}${tempUrl}`
        } else {
          res.data.data.path = `${this.origin}${tempUrl}`
        }
        // this.imgData = res.data.data
        this.imgUrl = res.data.data.path
        // console.log(this.imgUrl)

        await this.getTag()
        // canvas初始化
        this.initCanvas()
      }).finally(() => {
        // this.canvasLoading = false
      })
    },
    // 获取图片标注
    getPicAnnotation() {
      this.annotationLabelList.forEach((tagItem) => {
        tagItem.annotation_info.shapes.forEach((shapeItem) => {
          shapeItem.points.forEach((pointItem) => {
            pointItem[0] = Number((pointItem[0] / this.scale).toFixed(2))
            pointItem[1] = Number((pointItem[1] / this.scale).toFixed(2))
          })
        })
      })
      // console.log(this.pictureInfo.label_info, 88)
      // const temp = []
      // for (const i in this.pictureInfo.label_info) {
      //   const tagItem = this.pictureInfo.label_info[i]
      //   // tagItem.expend = false
      //   // if (tagItem.annotation_info && JSON.stringify(tagItem.annotation_info) !== '{}') {
      //   // 标注适应
      //   tagItem.annotation_info.shapes.forEach((shapeItem) => {
      //     shapeItem.points.forEach((pointItem) => {
      //       pointItem[0] = Number((pointItem[0] / this.scale).toFixed(2))
      //       pointItem[1] = Number((pointItem[1] / this.scale).toFixed(2))
      //     })
      //   })
      //   temp.push(tagItem)
      // }

      // this.annotationLabelList.forEach((item) => {
      //   if (item.name === tagItem.name) {
      //     Object.assign(item, {
      //       expend: false,
      //       annotation_file_id: tagItem.annotation_file_id,
      //       id: tagItem.id,
      //       name: tagItem.name,
      //       annotation_info: tagItem.annotation_info,
      //       annotation_task_id: tagItem.annotation_task_id
      //     })
      //     if (this.noSign) {
      //       this.labelChecked = item
      //       this.annotationChecked = item
      //     }
      //   }
      //   // }
      // })
      // this.labelList = temp
      // console.log(temp, 99)
      // }
      // 绘制
      this.drawImg()
    },
    startAnnotation() {
      this.points = []
      this.scale = 1

      this.getImgInfo()
    },
    // 上一页
    previousImg() {
      // 为了更新进度
      // getInfo(this.spaceId, this.annotationId).then((res) => {
      //   this.annotationInfo = res.data.data
      this.currentIndex -= 1
      // 边界判断
      if (this.currentIndex < 1) {
        this.currentIndex = 1
        this.$message({
          showClose: true,
          message: this.$t('common.isFistSheet'),
          type: 'warning'
        })
      } else {
        this.annotationChecked = {}
        this.labelChecked = ''
      }
      // 获取图片详情
      this.getImgInfo(this.currentIndex)
      // })
    },
    // 下一张
    nextImg(isInit) {
      // 为了更新进度
      // getInfo(this.spaceId, this.annotationId).then((res) => {
      //   this.annotationInfo = res.data.data

      this.currentIndex = Number(this.currentIndex) + 1
      // 边界判断
      if (this.currentIndex > Number(this.total)) {
        this.currentIndex = Number(this.total)
        this.$message({
          showClose: true,
          message: this.$t('common.isLastSheet'),
          type: 'warning'
        })
      } else {
        this.annotationChecked = {}
        this.labelChecked = ''
      }
      // 获取图片详情
      this.getImgInfo(this.currentIndex)
      // })
    },
    saveImgInfo() {
      console.log('annotationLabelList', this.annotationLabelList)
      const annotationLabelListTemp = JSON.parse(JSON.stringify(this.annotationLabelList))
      const havePoints = this.noSign ? annotationLabelListTemp.filter(item => item.name === this.labelChecked.name) : annotationLabelListTemp.filter(item => item.annotation_info.shapes.length > 0)
      console.log('havePoints', havePoints)
      const imgInfo = {
        label_info: [],
        annotation_file_id: this.fileId,
        // annotation_task_id: this.annotationId,
        collected: 'False',
        marked: 'True',
        property: {}
        // annotation_picture_id: this.pictureId
      }
      const annotation_info = []
      havePoints.forEach((item) => {
        if (item.property && JSON.stringify(item.property) !== '{}') {
          imgInfo.property = item.property
        }
        // 坐标点放大缩小回复
        item.annotation_info.shapes.forEach((shapeItem) => {
          shapeItem.points.forEach((pointItem) => {
            pointItem[0] = Math.round(pointItem[0] * this.scale)
            pointItem[1] = Math.round(pointItem[1] * this.scale)
          })
        })
        const shapeItem = {
          annotation_info: {
            shapes: item.annotation_info.shapes
          },
          name: item.name,
          label_id: item.id || ''
        }
        annotation_info.push(shapeItem)
      })
      imgInfo.label_info = annotation_info
      console.log('imgInfo', imgInfo)
      saveImgInfo(this.spaceId, this.pictureInfo.annotation_task_id, imgInfo).then(() => {
        console.log('save finish !', new Date().getTime())
      })
    },
    // 上一步or下一步
    async checkHandler(status) {
      this.componentsType === 'text_detect' && this.resetInputDialog()
      this.searchTag('')
      if (this.isEdit || this.noSign) {
        // 非管理者or协作者不走保存接口
        // if (this.isCanOperate) {
        //   await this.saveImgInfo()
        // }
        this.annotationLabelList = []
        status === 'up' ? this.previousImg() : this.nextImg('init')
      } else {
        this.annotationLabelList = []
        status === 'up' ? this.previousImg() : this.nextImg()
      }
    },
    async saveSign() {
      if (this.isCanOperate) {
        await this.saveImgInfo()
        this.$message({
          showClose: true,
          message: this.$t('common.saveSuccess'),
          type: 'success'
        })
        this.annotationLabelList = []
        this.getImgInfo()
      }
    },

    // 删除某个标记点
    deletePoint(index, item, name) {
      item.splice(index, 1)
      this.isEdit = true
      this.drawImg()
      // 文本检测，如果标签下没有标记，则删除该标签
      if (this.componentsType === 'text_detect' && item.length === 0) {
        const index = this.annotationLabelList.findIndex(item => item.name === name)
        this.annotationLabelList.splice(index, 1)
      }
    },
    // 过滤跳转数据
    replaceSkipNumber(e) {
      this.componentsType === 'text_detect' && this.resetInputDialog()
      this.skipNumber = this.skipNumber.replace(/[^\d]/g, '')
      if (e.code === 'Enter') {
        this.skipPageNumber()
      }
    },
    // 跳转到xx页
    skipPageNumber() {
      this.annotationLabelList = []
      if (Number(this.skipNumber) > 0 && Number(this.skipNumber) <= Number(this.total)) {
        this.getImgInfo(this.skipNumber)
      } else {
        this.$message({
          showClose: true,
          message: this.$t('common.numRule'),
          type: 'warning'
        })
      }
    },
    // 用户点击「多边形」这个多选框后,弹出提示框避免用户错误操作
    jumpHint() {
      // 更换时清除未确认的标签
      if (this.componentsType === 'text_detect') {
        this.drawImg()
        this.isShowInputDialog = false
      }
      if (this.isPolygon === 'polygon') {
        this.$message({
          showClose: true,
          message: this.$t('common.polygonRule'),
          type: 'info'
        })
      }
    },
    // 确认标注
    confirmAnnotxt() {
      this.$refs.inputForm.validate((valid) => {
        if (!valid) {
          return
        }
        if (this.isPolygon === 'rectangle') {
          this.recordData(this.inputForm.textName)
        } else {
          this.recordPolygonData(this.inputForm.textName)
        }
        this.resetInputDialog()
      })
    },
    // 文本检测关闭输入弹窗
    resetInputDialog() {
      this.isShowInputDialog = false
      this.inputForm.textName = ''
      this.drawImg()
    }
  }
}
</script>
<style lang="scss" scoped>
@import './index.scss';
</style>

