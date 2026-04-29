import Vue from 'vue';
import { get } from 'vuex-pathify';

// api
import ManualAnnotationService from '@/services/manual-annotation.service';
// dialogs
import CreateManualAnnotation from '../dialogs/create-manual-annotation.vue';

export default {
  name: 'ManualAnnotationList',
  data() {
    return {
      annotationCount: 0,
      isShow: true,
      autoAnnotation: [],
      tableLoading: false,
      editType: 'create',
      currentItem: {},
      curPage: 1,
      pageSize: 100000,
      emptyText: '暂无数据',
      currentPageData: [],
    };
  },

  components: {
    CreateManualAnnotation,
  },

  mounted() {
    this.init();
  },

  computed: {
    ...get('space/*'),
  },

  methods: {
    init() {
      this.$_unitDate = Vue.filter('unix_date');
      this.getAnnotationList();
    },
    // 获取手动标注列表
    getAnnotationList() {
      this.tableLoading = true;
      ManualAnnotationService.list(this.space.id).then((res) => {
        this.autoAnnotation = res;
        this.annotationCount = res.length;
      }).finally(() => {
        this.tableLoading = false;
      });
    },

    openEditAnnotation(item) {
      this.editType = 'edit';
      this.currentItem = item;
      this.$refs.annotationDialog.show();
    },

    deleteAnnotation(item) {
      ManualAnnotationService.delete(this.space.id, item.id).then(() => {
        this.getAnnotationList();
        this.$message({
          showClose: true,
          message: '任务删除成功！',
          type: 'success'
        });
      });
    },

    // dialogs control
    openDialog() {
      this.editType = 'create';
      this.$refs.annotationDialog.show();
    },

    closeDialog() {
      this.currentItem = {};
    },

    checkStatus(data) {
      if (this.editType === 'create') {
        this.createManualAnnotation(data);
      } else {
        this.updateManualAnnotation(data);
      }
    },

    // 新建手动标注
    createManualAnnotation(data) {
      const annotation = {
        name: data.name,
        source_path: data.sourceAddress,
        destination_path: data.targetAddress,
        data_type: data.data_type,
        type: data.type
      };
      ManualAnnotationService.create(this.space.id, annotation).then(() => {
        this.getAnnotationList();
        this.$message({
          showClose: true,
          message: '任务创建成功！',
          type: 'success'
        });
      });
    },

    // 编辑手动标注
    updateManualAnnotation(data) {
      const annotation = {
        name: data.name,
      };
      ManualAnnotationService.revise(this.space.id, this.currentItem.id, annotation).then(() => {
        this.getAnnotationList();
        this.$message({
          showClose: true,
          message: '任务信息修改成功！',
          type: 'success'
        });
      });
    },

    // 跳转详情页
    goToAnnotatioDetail(item) {
      this.$router.push({
        name: 'ManualAnnotationDetailList',
        params: {
          id: item.id,
        },
      });
      // window.localStorage.setItem('annotationTask', JSON.stringify(item));
    },

    // 转换时间戳
    updateDateFormat(row) {
      return this.$_unitDate(row.updated_at);
    },

    // 转换类型
    dataFormat(row) {
      return this.$_unitType(row.data_type);
    },
    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      this.currentPageData = this.calcPageNumber(page);
      // console.log('currentPage: ', this.curPage);
    },
    // 计算分页数字
    calcPageNumber(pageNum) {
      const arr = [];
      arr[0] = this.pageSize * (pageNum - 1);
      arr[1] = this.pageSize * pageNum;
      return this.datasets.slice(arr[0], arr[1]);
    },
  },
};
