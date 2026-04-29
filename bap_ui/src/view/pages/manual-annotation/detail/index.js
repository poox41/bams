import { get } from 'vuex-pathify';
import CreateLabel from '../components/create-label.vue';
import DeleteLabel from '../components/delete-label.vue';
// api
import ManualAnnotationService from '@/services/manual-annotation.service';
// import DatasetService from '@/services/dataset.service';

export default {
  name: 'ManualAnnotation',
  components: {
    CreateLabel, DeleteLabel
  },
  data() {
    return {
      tagValue: '', // 标签栏标签
      labelChecked: false,
      annotationLabelList: [], // 保存用,所有的标签列表
      annotationLabelListShow: [], // 标签列表搜索后的结果
      annotationChecked: {},
      pictureId: '', // 正在操作的图片的id
      isEdit: false, // 图片是否修改
      tagsLoading: false,
      canvasLoading: false, // canvasloading

      // 之前逻辑
      annotationId: '',
      annotationInfo: {},
      currentIndex: '', // 当前图片的index
      localPath: '',
      imgUrl: '',
      percentage: 0,
      // imgUrl: require('./test.jpg'), // eslint-disable-line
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
        endY: 0,
      },
      drag: false, // 判断用户是否完成拖拽行为
      points: [], // 要传给后端的所有数据
      lineColor: 'rgb(255, 0, 0)', // 框的颜色,
      imgData: '',
      collectStatus: false, // 收藏夹状态
      collectPicList: [],
      skipNumber: '', // 跳转数量
      projectInfoStatus: false,
      checked: false,
      isPolygon: 'rectangle',
      datasetStatus: false,
      form: {
        name: '',
        description: '',
        data_type: 'unstructured',
        import_method: 'server',
        file_path: '',
      },
      rules: {
        name: [
          { required: true, message: '请填写数据集名称', trigger: 'blur' },
          { pattern: /^[a-z0-9-]+$/, message: '名称只能由小写字母、数字和 - 组成' },
        ],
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
      averageAccuracy: 0,
    };
  },
  created() {
    this.dynamicsizes();
  },
  mounted() {
    this.annotationId = this.$route.params.id;
    this.currentIndex = this.$route.params.picIndex;
    this.initCanvas();
    this.getAnnotationInfo();
  },

  computed: {
    ...get('space/*'),
    getPercentage() {
      return Math.floor(this.currentIndex / this.annotationInfo.total * 100) || 0;
    },
  },

  methods: {
    // 根据分辨率获取缩略图首屏数据
    dynamicsizes() {
      // 分辨率界限
      const screenBound = [768, 850, 1050, 1180, 1280, 1500, 1800, 1920, 999999];
      const index = screenBound.findIndex(item => item > window.screen.width);
      let maxWidth = 880;
      switch (index) {
        case 0:
        case 1:
          maxWidth = 400;
          break;
        case 2:
          maxWidth = 520;
          break;
        case 3:
          maxWidth = 620;
          break;
        case 4:
          maxWidth = 640;
          break;
        case 5:
          maxWidth = 740;
          break;
        case 6:
          maxWidth = 880;
          break;
        case 7:
          maxWidth = 980;
          break;
        default:
          maxWidth = 1100;
      }
      this.maxWidth = maxWidth;
    },
    // label选择
    changeLabelSelected(item) {
      this.annotationChecked = item;
    },
    operateExpend(item) {
      item.expend = !item.expend; // eslint-disable-line
    },
    // 标签添加
    createLabel() {
      this.$refs.labelDialog.show();
    },
     // 删除标签
    deleteLabel() {
      this.$refs.labelDelete.show();
    },
    // 标签列表
    searchTag(val) {
      this.tagValue = val;
      this.annotationLabelListShow = val ? this.annotationLabelList.filter(item => item.name.includes(val)) : this.annotationLabelList;
    },
    // 回退
    back() {
      this.$router.push({
        name: 'ManualAnnotationDetailList'
      });
    },


    // 之前逻辑
    getReSultNumber(index) {
      return `${index + 1}：`;
    },
    // 获取当前标注的相关信息
    getAnnotationInfo(isStart) {
      ManualAnnotationService.get(this.space.id, this.annotationId).then((res) => {
        this.annotationInfo = res;
        this.averageAccuracy = res.average_accuracy ? Number(res.average_accuracy * 100).toFixed(2) : '0.00';
        this.collectPicList = res.collected_image_list || [];
        // 收藏时不调用下面接口
        if (!isStart) {
          this.startAnnotation();
        }
      });
    },

    // 初始化canvas和相关事件
    initCanvas() {
      var canvas = document.getElementById("canvas");
      var c = canvas.getContext("2d");
      // 声明一个img对象
      var img = new Image();
      img.src = this.imgUrl;

      // 图片加载完成后设定canvas大小并调用drawImage()方法
      img.onload = () => {
        console.log('图片加载', img.complete);
        this.imgWidth = img.width;
        this.imgHeight = img.height;
        this.transformImgSize(this.imgWidth, this.imgHeight);
        canvas.width = this.imgWidth / this.scale;
        canvas.height = this.imgHeight / this.scale;
        c.drawImage(img, 0, 0, canvas.width, canvas.height);
        this.drawImg();
        console.log('初始化绘制');
      };

      // 鼠标点击事件
      canvas.onmousedown = (event) => {
        if (!this.labelChecked) {
          this.$message({
            showClose: true,
            message: '请先选择标签再进行标注！',
            type: 'error'
          });
          return;
        }
        if (this.isPolygon === 'rectangle') {
          // 初始化宽度和高度
          this.width = 0;
          this.height = 0;
          this.mouse.originX = event.offsetX;
          this.mouse.originY = event.offsetY;
          this.drag = true;
        } else {
          // 用户选择多边形画框
          if (this.isFinished) {
            this.endPointX = undefined;
            this.endPointY = undefined;
            this.polygonPoints = [];
          } else {
            this.endPointX = this.startPointX;
            this.endPointY = this.startPointY;
          }

          // 如果最后一个点和第一个点很近（即用户想让它们重合），则让最后一个点的坐标等于第一个点的坐标
          if (Math.abs(this.originX - event.offsetX) < 5 && Math.abs(this.originY - event.offsetY) < 5) {
            this.startPointX = this.originX;
            this.startPointY = this.originY;
            this.isFinished = true;
            if (!this.checked) {
              // this.recordPolygonData("无标签");
              this.recordPolygonData(this.annotationChecked.name);
            }
            console.log('多边形点', this.polygonPoints);
            let polygonMinX = 99999999;
            let polygonMaxX = 0;
            let polygonMinY = 99999999;
            let polygonMaxY = 0;
            this.polygonPoints.forEach((item) => {
              item[0] < polygonMinX ? polygonMinX = item[0] : null; // eslint-disable-line
              item[0] > polygonMaxX ? polygonMaxX = item[0] : null; // eslint-disable-line
              item[1] < polygonMinY ? polygonMinY = item[1] : null; // eslint-disable-line
              item[1] > polygonMaxY ? polygonMaxY = item[1] : null; // eslint-disable-line
            });
            // 多边形绘制结束显示标签
            c.fillStyle = 'red';
            c.font = '14px sans-serif';
            c.fillText(this.annotationChecked.name, polygonMinX, polygonMinY + (polygonMaxY - polygonMinY) / 2);
          } else {
            this.startPointX = event.offsetX;
            this.startPointY = event.offsetY;
            this.isFinished = false;
            this.polygonPoints.push([this.startPointX, this.startPointY]);
          }
          // 记录第一个点的横纵坐标
          if (!this.endPointX) {
            this.originX = event.offsetX;
            this.originY = event.offsetY;
          }

          this.drawCircle(this.startPointX, this.startPointY, 2);
          this.drawLine(this.startPointX, this.startPointY, this.endPointX, this.endPointY);
        }
      };

      // 鼠标拖动事件
      canvas.onmousemove = (event) => {
        if (this.drag) {
          this.mouse.endX = event.offsetX;
          this.mouse.endY = event.offsetY;
          this.width = this.mouse.endX - this.mouse.originX;
          this.height = this.mouse.endY - this.mouse.originY;
          c.clearRect(0, 0, img.width / this.scale, img.height / this.scale);
          c.drawImage(img, 0, 0, img.width / this.scale, img.height / this.scale);
          this.drawImg();
          this.drawRect(this.mouse.originX, this.mouse.originY, this.width, this.height);

        }
      };

      // 鼠标松开事件
      canvas.onmouseup = () => {
        // 需先选择标签再进行绘制
        if (!this.labelChecked) {
          return;
        }
        this.drag = false;
        if (this.isPolygon === 'rectangle') {
          // if语句防止用户不小心点击了图片就记录点坐标(仅当高于5像素点时记录)
          if (Math.abs(this.width) > 5 && Math.abs(this.height) > 5) {
            if (this.checked === true) {
              this.openInputDialog();
            } else {
              // this.recordData("无标签");
              this.recordData(this.annotationChecked.name);
              this.drawImg();
            }
          } else {
            this.$message({
              showClose: true,
              message: '标注的矩形长宽不能低于5px！',
              type: 'error'
            });
            this.drawImg();
          }
        }
        if (this.isPolygon === 'polygon') {
          if (this.checked === true && this.isFinished) {
            this.openInputDialog();
          } else {
            // do nothing
          }
        }
      };
    },

    // 调整导入图片的大小
    transformImgSize(width, height) {
      if (width > this.maxWidth && height > this.maxHeight) {
        const scaleX = width / this.maxWidth;
        const scaleY = height / this.maxHeight;
        this.scale = scaleX > scaleY ? scaleX : scaleY;
      } else if (width > this.maxWidth) {
        this.scale = width / this.maxWidth;
      } else if (height > this.maxHeight) {
        this.scale = height / this.maxHeight;
      }
      console.log('scale', this.scale);
    },

    // 画框
    drawRect(x, y, width, height) {
      var c = document.getElementById("canvas").getContext("2d");
      c.strokeStyle = this.lineColor;
      c.strokeRect(x, y, width, height);
    },

    // 画线 (目前用于“多边形画框功能中，连接两个点”这个功能)
    drawLine(startX, startY, endX, endY) {
      var c = document.getElementById("canvas").getContext("2d");
      c.beginPath();
      c.strokeStyle = "red";
      c.moveTo(startX, startY);
      c.lineTo(endX, endY);
      c.stroke();
      c.closePath();
    },

    // 画圆 （目前用于“多边形画框功能中，点击后出现一个点”这个功能）
    drawCircle(x, y, r) {
      var c = document.getElementById("canvas").getContext("2d");
      c.beginPath();
      c.strokeStyle = "red";
      c.arc(x, y, r, 0, 2 * Math.PI);
      c.fillStyle = "red";
      c.fill();
      c.closePath();
    },

    // 输入标注名称
    openInputDialog() {
      this.$prompt('请输入标注名称', '', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
      }).then(({ value }) => {
        if (!value) {
          this.$message({
            showClose: true,
            message: '标注名称不能为空！',
            type: 'error'
          });
        } else if (this.isPolygon === 'rectangle') {
          this.recordData(value);
        } else {
          this.recordPolygonData(value);
        }
        this.drawImg();
      }).catch(() => {
        this.drawImg();
      });
    },

    // 根据已有点绘制打标图形
    drawImg() {
      var canvas = document.getElementById("canvas");
      var c = canvas.getContext("2d");
      // 声明一个img对象
      var img = new Image();
      img.src = this.imgUrl;
      c.drawImage(img, 0, 0, img.width / this.scale, img.height / this.scale);

      // this.points.forEach((element) => {
      //   var x1 = element.shapes.points[0][0];
      //   var y1 = element.shapes.points[0][1];
      //   var x3 = element.shapes.points[2][0];
      //   var y3 = element.shapes.points[2][1];
      //   this.drawRect(x1, y1, (x3 - x1), (y3 - y1));
      // });
      console.log('annotationLabelList', this.annotationLabelList);
      this.annotationLabelList.forEach((annotationItem) => {
        annotationItem.tag_info.shapes.forEach((shapeItem) => {
            let previousPointX = 0;
            let previousPointY = 0;
            const firstPointX = shapeItem.points[0][0];
            const firstPointY = shapeItem.points[0][1];
            // 多边形
            let polygonMinX = 99999999;
            let polygonMaxX = 0;
            let polygonMinY = 99999999;
            let polygonMaxY = 0;
            shapeItem.points.forEach((item) => {
              this.drawCircle(item[0], item[1], 2);
              if (previousPointX === 0) {
                previousPointX = item[0]; // eslint-disable-line
                previousPointY = item[1]; // eslint-disable-line
              } else {
                this.drawLine(item[0], item[1], previousPointX, previousPointY);
                previousPointX = item[0]; // eslint-disable-line
                previousPointY = item[1]; // eslint-disable-line
              }
              // 图形label位置计算
              item[0] < polygonMinX ? polygonMinX = item[0] : null; // eslint-disable-line
              item[0] > polygonMaxX ? polygonMaxX = item[0] : null; // eslint-disable-line
              item[1] < polygonMinY ? polygonMinY = item[1] : null; // eslint-disable-line
              item[1] > polygonMaxY ? polygonMaxY = item[1] : null; // eslint-disable-line
            });
            // 标签绘制
            c.fillStyle = 'red';
            c.font = '14px sans-serif';
            c.fillText(annotationItem.name, polygonMinX, polygonMinY + (polygonMaxY - polygonMinY) / 2);

            this.drawLine(previousPointX, previousPointY, firstPointX, firstPointY);
        });
      });
      // this.points.forEach((element) => {
      //   let previousPointX = 0;
      //   let previousPointY = 0;
      //   const firstPointX = element.shapes.points[0][0];
      //   const firstPointY = element.shapes.points[0][1];
      //   // 多边形
      //   let polygonMinX = 99999999;
      //   let polygonMaxX = 0;
      //   let polygonMinY = 99999999;
      //   let polygonMaxY = 0;
      //   element.shapes.points.forEach((item) => {
      //     this.drawCircle(item[0], item[1], 2);
      //     if (previousPointX === 0) {
      //       previousPointX = item[0]; // eslint-disable-line
      //       previousPointY = item[1]; // eslint-disable-line
      //     } else {
      //       this.drawLine(item[0], item[1], previousPointX, previousPointY);
      //       previousPointX = item[0]; // eslint-disable-line
      //       previousPointY = item[1]; // eslint-disable-line
      //     }
      //     // 图形label位置计算
      //     item[0] < polygonMinX ? polygonMinX = item[0] : null; // eslint-disable-line
      //     item[0] > polygonMaxX ? polygonMaxX = item[0] : null; // eslint-disable-line
      //     item[1] < polygonMinY ? polygonMinY = item[1] : null; // eslint-disable-line
      //     item[1] > polygonMaxY ? polygonMaxY = item[1] : null; // eslint-disable-line
      //   });
      //   // 标签绘制
      //   c.fillStyle = 'red';
      //   c.font = '14px sans-serif';
      //   c.fillText(element.shapes.label, polygonMinX, polygonMinY + (polygonMaxY - polygonMinY) / 2);

      //   this.drawLine(previousPointX, previousPointY, firstPointX, firstPointY);
      // });
    },

    // 将相关数据存入points变量传给后端(矩形)
    recordData() {
      this.isEdit = true;
      const x1 = this.mouse.originX;
      const y1 = this.mouse.originY;
      const x2 = this.mouse.originX + this.width;
      const y2 = this.mouse.originY;
      const x3 = this.mouse.originX + this.width;
      const y3 = this.mouse.originY + this.height;
      const x4 = this.mouse.originX;
      const y4 = this.mouse.originY + this.height;

      // const label = name;
      const points = [
        [x1, y1],
        [x2, y2],
        [x3, y3],
        [x4, y4],
      ];
      // const shapeType = 'rectangle';
      // const shape = {
      //   label: label,
      //   points: points,
      //   shape_type: shapeType,
      // };

      // const lineColor = [
      //   255,
      //   0,
      //   0,
      // ];

      // const index = String(this.currentIndex);
      const imageWidth = String(this.imgWidth);
      const imageHeight = String(this.imgHeight);
      // const imagePath = this.localPath;

      // this.points.push({
      //   image_height: imageHeight,
      //   image_path: imagePath,
      //   image_width: imageWidth,
      //   index: index,
      //   line_color: lineColor,
      //   shapes: shape,
      // });
      const shapesItem = {
        points: points,
        line_color: [255, 0, 0],
        shape_text: '',
        shape_type: 'rectangle',

      };
      const property = {
        image_height: imageHeight,
        image_width: imageWidth,
      };
      this.annotationChecked.property = property;
      // console.log(this.annotationChecked, shapesItem);
      this.annotationChecked.tag_info.shapes.push(shapesItem);
      console.log(this.annotationChecked);

    },

    // 将相关数据存入points变量传给后端(多边形)
    recordPolygonData() {
      this.isEdit = true;
      // const label = name;
      const points = this.polygonPoints;
      // const shapeType = 'polygon';
      // const shape = {
      //   label: label,
      //   points: points,
      //   shape_type: shapeType,
      // };

      // const lineColor = [
      //   255,
      //   0,
      //   0,
      // ];

      // const index = String(this.currentIndex);
      const imageWidth = String(this.imgWidth);
      const imageHeight = String(this.imgHeight);
      // const imagePath = this.localPath;

      // this.points.push({
      //   image_height: imageHeight,
      //   image_path: imagePath,
      //   image_width: imageWidth,
      //   index: index,
      //   line_color: lineColor,
      //   shapes: shape,
      // });
      const shapesItem = {
        points: points,
        line_color: [255, 0, 0],
        shape_text: '',
        shape_type: 'polygon'
      };
      const property = {
        image_height: imageHeight,
        image_width: imageWidth,
      };
      this.annotationChecked.property = property;
      // console.log(this.annotationChecked, shapesItem);
      this.annotationChecked.tag_info.shapes.push(shapesItem);
    },

    // 重写points的结构, 转换成符合后端需求的格式。（此段代码可以优化 -> 与recordData/recordPolygonData方法合并）
    convertData() {
      const imageHeight = this.points[0].image_height;
      const imageWidth = this.points[0].image_width;
      const index = this.points[0].index; // eslint-disable-line
      const imagePath = this.points[0].image_path;
      const lineColor = this.points[0].line_color;

      // 因为图片可能缩放，要将坐标点根据scale参数转换成原图的坐标点
      const shapes = [];
      this.points.forEach((element) => {
        const points = [];
        if (this.scale !== 1) {
          element.shapes.points.forEach((item) => {
            // points.push([item[0] * this.scale, item[1] * this.scale]);
            points.push([Math.round(item[0] * this.scale), Math.round(item[1] * this.scale)]);
          });
          shapes.push({
            label: element.shapes.label,
            points: points,
            shape_type: element.shapes.shape_type,
          });
        } else {
          shapes.push({
            label: element.shapes.label,
            points: element.shapes.points,
            shape_type: element.shapes.shape_type,
          });
        }
      });

      const newData = {
        image_height: imageHeight,
        image_path: imagePath,
        image_width: imageWidth,
        index: index,
        line_color: lineColor,
        shapes: shapes,
      };

      return newData;
    },

    // 获取图片信息
    getImgInfo(index) {
      // 清除已记录的所有点
      this.points = [];
      this.scale = 1;
      this.isEdit = false;

      this.canvasLoading = true;
      ManualAnnotationService.getImgInfo(this.space.id, this.annotationId, index).then((res) => {
        // 获取图片标签
        this.pictureId = res.id;
        // 本地暂时写死IP和Port
        this.currentIndex = index;
        this.localPath = res.path;
        if (window.location.hostname === 'localhost') {
          const api = process.env.VUE_APP_API_ANNOTATION;
          res.path = `${api}${res.path}`;
        } else {
          res.path = `${window.location.origin}${res.path}`;
        }
        this.imgData = res;
        this.imgUrl = res.path;
        if (JSON.stringify(res.property) !== "{}") {
          const imageWidth = res.property.image_width;
          const imageHeight = res.property.image_height;
          this.transformImgSize(imageWidth, imageHeight);
        }
        // 把用户之前画的点重新标在图上
        this.getPicAnnotation();
      }).finally(() => {
        this.canvasLoading = false;
      });
      // api
      // ManualAnnotationService.getImg(this.space.id, this.annotationId, index).then((res) => {
      //   // 获取图片标签
      //   this.pictureId = res.id;
      //   this.getPicAnnotation(res.id);
      //   // 本地暂时写死IP和Port
      //   this.currentIndex = index;
      //   this.localPath = res.path;
      //   if (window.location.hostname === 'localhost') {
      //     const api = process.env.VUE_APP_API_ANNOTATION;
      //     res.path = `${api}${res.path}`;
      //   } else {
      //     res.path = `${window.location.origin}${res.path}`;
      //   }
      //   this.imgData = res;
      //   this.imgUrl = res.path;

      //   // 把用户之前画的点重新标在图上
        // if (JSON.stringify(res.annotation_info) !== "{}") {
        //   const index1 = res.index;
        //   const imageWidth = res.annotation_info.image_width;
        //   const imageHeight = res.annotation_info.image_height;
        //   const imagePath = this.localPath;

        //   this.transformImgSize(imageWidth, imageHeight);

        //   // 将点坐标除以scale
        //   res.annotation_info.shapes.forEach((element) => {
        //     const newPoints = [];
        //     element.points.forEach((item) => {
        //       newPoints.push([item[0] / this.scale, item[1] / this.scale]);
        //     });

        //     const newShape = {
        //       label: element.label,
        //       points: newPoints,
        //       shape_type: element.shape_type,
        //     };

        //     this.points.push({
        //       image_height: imageHeight,
        //       image_path: imagePath,
        //       image_width: imageWidth,
        //       index: index1,
        //       line_color: res.annotation_info.line_color,
        //       shapes: newShape,
        //     });
        //   });
        // }
        // this.initCanvas();
      // });
    },
     // 获取图片标注
    getPicAnnotation() {
      this.tagsLoading = true;
      ManualAnnotationService.getPicAnnotation(this.space.id, this.annotationId, this.pictureId).then((res) => {
        res.picture_tags.forEach((tagItem) => {
          tagItem.expend = false; // eslint-disable-line
          if (tagItem.tag_info && JSON.stringify(tagItem.tag_info) !== '{}') {
            // 标注适应
            tagItem.tag_info.shapes.forEach((shapeItem) => {
              shapeItem.points.forEach((pointItem) => {
                // pointItem[0] = Math.round( pointItem[0]/this.scale); // eslint-disable-line
                // pointItem[1] = Math.round( pointItem[1]/this.scale); // eslint-disable-line
                pointItem[0] = Number((pointItem[0]/this.scale).toFixed(2)); // eslint-disable-line
                pointItem[1] = Number((pointItem[1]/this.scale).toFixed(2)); // eslint-disable-line
              });
            });
          } else {
            tagItem.tag_info = { // eslint-disable-line
              shapes: []
            };
          }
        });
        // 标注适应
        // res.picture_tags.forEach((item) => {
        //   if (item.tag_info.shapes.length) {
        //     item.tag_info.shapes.forEach((shapeItem) => {
        //       shapeItem.points.forEach((pointItem) => {
        //         pointItem[0] /= this.scale; // eslint-disable-line
        //         pointItem[1] /= this.scale; // eslint-disable-line
        //       });
        //     });
        //   }
        // });
        this.annotationLabelList = res.picture_tags;
        this.annotationLabelListShow = res.picture_tags;
        this.initCanvas();
      }).finally(() => {
        this.tagsLoading = false;
      });
    },
    startAnnotation() {
      this.points = [];
      this.scale = 1;
      // if (this.annotationInfo.annotated === this.annotationInfo.total) {
      //   this.currentIndex = Number(this.annotationInfo.annotated);
      // } else {
      //   this.currentIndex = Number(this.annotationInfo.annotated) + 1;
      // }
      this.getImgInfo(this.currentIndex);
    },
    // 上一页
    previousImg() {
      // 为了更新进度
      ManualAnnotationService.get(this.space.id, this.annotationId).then((res) => {
        this.annotationInfo = res;
        this.collectPicList = res.collected_image_list || [];

        if (this.collectStatus && this.collectPicList.length > 0) {
          if (this.currentIndex === this.collectPicList[0]) {
            this.collectStatus = false;
            this.currentIndex = Number(this.currentIndex) - 1;
          } else {
            this.currentIndex = this.collectPicList[this.collectPicList.indexOf(`${this.currentIndex}`) - 1];
          }
        } else {
          this.collectStatus = false;
          this.currentIndex = Number(this.imgData.index) - 1;
        }
        // 边界判断
        if (this.currentIndex < 1) {
          this.currentIndex = 1;
          this.$message({
            showClose: true,
            message: '当前是第一张',
            type: 'warning'
          });
        }
        // 获取图片详情
        this.getImgInfo(this.currentIndex);
      });
    },
    // 下一张
    nextImg(isInit) {
      // 为了更新进度
      ManualAnnotationService.get(this.space.id, this.annotationId).then((res) => {
        this.annotationInfo = res;
        this.collectPicList = res.collected_image_list || [];
        this.averageAccuracy = Number(res.average_accuracy * 100).toFixed(2);
        if (this.collectStatus && this.collectPicList.length > 0) {
          if (isInit === 'init') {
            // eslint-disable-next-line
            this.currentIndex = this.collectPicList[0];
          } else if (this.currentIndex === this.collectPicList[this.collectPicList.length - 1]) {
            this.currentIndex = Number(this.currentIndex) + 1;
          } else {
            this.currentIndex = this.collectPicList[this.collectPicList.indexOf(this.currentIndex) + 1];
          }
        } else {
          this.collectStatus = false;
          this.currentIndex = Number(this.imgData.index) + 1;
        }
        // 边界判断
        if (this.currentIndex > Number(this.annotationInfo.total)) {
          this.currentIndex = Number(this.imgData.index);
          this.$message({
            showClose: true,
            message: '当前是最后一张',
            type: 'warning'
          });
        }
        // 获取图片详情
        this.getImgInfo(this.currentIndex);
      });
    },
    saveImgInfo() {
      console.log('annotationLabelList', this.annotationLabelList);
      const annotationLabelListTemp = JSON.parse(JSON.stringify(this.annotationLabelList));
      const havePoints = annotationLabelListTemp.filter(item => item.tag_info.shapes.length > 0);
      console.log('havePoints', havePoints);
      const imgInfo = {
        annotation_info: [],
        annotation_task_id: this.annotationId,
        collected: "False",
        marked: "True",
        property: {},
        annotation_picture_id: this.pictureId
      };
      const annotation_info = [];
      havePoints.forEach((item) => {
        if (item.property && JSON.stringify(item.property) !== '{}') {
          imgInfo.property = item.property;
        }
        // 坐标点放大缩小回复
        item.tag_info.shapes.forEach((shapeItem) => {
          shapeItem.points.forEach((pointItem) => {
            pointItem[0] =  Math.round(pointItem[0] * this.scale); // eslint-disable-line
            pointItem[1] = Math.round(pointItem[1] * this.scale); // eslint-disable-line
          });
        });
        const shapeItem = {
          tag_info: {
            shapes: item.tag_info.shapes
          },
          name: item.name,
          tag_id: item.id || ""
        };
        annotation_info.push(shapeItem);
      });
      imgInfo.annotation_info = annotation_info;
      console.log('imgInfo', imgInfo);
      ManualAnnotationService.saveImgInfo(this.space.id, imgInfo).then(() => {
        console.log('save finish !', new Date().getTime());
      });
    },
    // 保存标记
    savePoint() {
      // if (this.points.length) {
      //   const pointsInfo = this.convertData();
      //   ManualAnnotationService.save(this.space.id, this.annotationId, pointsInfo).then(() => {
      //     status === 'up' ? this.previousImg() : this.nextImg('init');
      //   });
      // } else {
      //   status === 'up' ? this.previousImg() : this.nextImg();
      // }
      const pointsInfo = this.convertData();
      ManualAnnotationService.save(this.space.id, this.annotationId, pointsInfo).then(() => {
        console.log('save finish !', new Date().getTime());
      });
    },
    // 上一步or下一步
    async checkHandler(status) {
      this.searchTag('');
      if (this.isEdit) {
        // await this.savePoint();
        await this.saveImgInfo();
        status === 'up' ? this.previousImg() : this.nextImg('init');
      } else {
        status === 'up' ? this.previousImg() : this.nextImg();
      }
    },
    // 识别标记内容
    // recognitionContent() {
    //   const loading = this.$loading({
    //     lock: true,
    //     text: '识别中……',
    //     spinner: 'el-icon-loading',
    //     background: 'rgba(0, 0, 0, 0.7)'
    //   });
    //   if (this.points.length > 0) {
    //     const pointsInfo = this.convertData();
    //     ManualAnnotationService.recognition(this.space.id, this.annotationId, pointsInfo).then((res) => {
    //       if (res) {
    //         this.recognitionStatus = true;
    //         // 获取自动识别信息
    //         const shapesData = res.shapes;
    //         this.points = [];
    //         shapesData.forEach((element) => {
    //           const newPoints = [];
    //           element.points.forEach((item) => {
    //             newPoints.push([item[0] / this.scale, item[1] / this.scale]);
    //           });

    //           const newShape = {
    //             label: element.label,
    //             points: newPoints,
    //             shape_type: element.shape_type,
    //           };

    //           this.points.push({
    //             image_height: res.image_height,
    //             image_path: res.image_path,
    //             image_width: res.image_width,
    //             index: res.index,
    //             line_color: res.line_color,
    //             shapes: newShape,
    //           });
    //         });
    //         this.savePoint();
    //       }
    //       loading.close();
    //     });
    //   } else {
    //     this.$message({
    //       showClose: true,
    //       message: '请标注后再进行识别！',
    //       type: 'warning'
    //     });
    //   }
    // },

    // 删除某个标记点
    deletePoint(index, item) {
      // console.log(this.annotationLabelList);
      item.splice(index, 1);
      this.isEdit = true;
      // this.points.splice(index, 1);
      // this.polygonPoints.splice(index, 1);
      this.drawImg();

    },
    // 过滤跳转数据
    replaceSkipNumber(e) {
      this.skipNumber = this.skipNumber.replace(/[^\d]/g, '');
      if (e.code === 'Enter') {
        this.skipPageNumber();
      }
    },
    // 跳转到xx页
    skipPageNumber() {
      this.collectStatus = false;
      if (Number(this.skipNumber) > 0 && Number(this.skipNumber) <= Number(this.annotationInfo.total)) {
        this.getImgInfo(this.skipNumber);
      } else {
        this.$message({
          showClose: true,
          message: '数字不应小于1或者大于照片总数',
          type: 'warning'
        });
      }
    },
    // // 发布数据集
    // createDataset() {
    //   this.datasetStatus = false;
    //   this.form.file_path = `${this.annotationInfo.source_path};${this.annotationInfo.destination_path}`;
    //   const dataset = this.form;
    //   DatasetService.create(this.space.id, dataset).then(() => {
    //     this.$message({
    //       showClose: true,
    //       message: '数据集创建成功！',
    //       type: 'success'
    //     });
    //   });
    // },
    // 切换收藏状态
    switchCollectStatus() {
      // eslint-disable-next-line
      let data = { collected: 'True' };
      if (this.imgData.collected === 'True') {
        data.collected = 'False';
      }
      ManualAnnotationService.collect(this.space.id, this.annotationId, this.currentIndex, data).then((res) => {
        this.imgData.collected = res.collected;
        this.getAnnotationInfo(true);
      });
    },
    // 打开收藏夹工作流
    switchAnnotationWorkflow() {
      if (this.collectPicList.length > 0) {
        this.collectStatus = !this.collectStatus;
        if (this.collectStatus) {
          this.nextImg('init');
        }
      } else {
        this.$message({
          showClose: true,
          message: '暂时没有收藏的照片',
          type: 'warning'
        });
      }
    },
    // 打开项目信息弹层
    openProjectInfo() {
      this.projectInfoStatus = !this.projectInfoStatus;
    },
    // 切换发布数据集弹层
    switchDataSetPopup() {
      this.datasetStatus = !this.datasetStatus;
      this.projectInfoStatus = false;
      this.form.name = '';
      this.form.description = '';
    },

    // 用户点击「多边形」这个多选框后，弹出提示框避免用户错误操作
    jumpHint() {
      if (this.isPolygon === 'polygon') {
        this.$message({
          showClose: true,
          message: '多边形的最后一个点和第一个点必须重合',
          type: 'info'
        });
      }
    },
  },
};
