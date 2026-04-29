import Vue from 'vue';
import { get } from 'vuex-pathify';

// api
import TFservingService from '@/services/tf-serving.service';
// import TFservingService from '@/services/project.service';
import CreateWorkbench from '../dialogs/create-workbench.vue';
// dialogs
import CreateServing from '../dialogs/create-serving.vue';

export default {
  name: 'ServingList',
  components: { CreateServing, CreateWorkbench },
  data() {
    return {
      dataList: [],
      isCreateShow: false,
      editType: 'create',
      totalCount: 0,
      page: 1,
      limit: 10,
      emptyText: '暂无数据',
      search: '',
      specId: '', // 需要修改的数据id
      listTimer: null,
      selectedRow: {},
    };
  },
  created() {
    this.$_unitDate = Vue.filter('unix_date');
    this.getDataList();
    this.listTimer = setInterval(() => {
      this.getDataList();
    }, 8000);
  },
  beforeDestroy() {
    clearInterval(this.listTimer);
    this.listTimer = null;
  },
  computed: {
    ...get('space/*'),
    // 配置是否显示
    settingShow() {
      return function(row) { // eslint-disable-line
        return row.status === 'READY';
      };
    },
    // 删除按钮是否显示
    deleteShow() {
      return function(row) { // eslint-disable-line
        return row.status === 'READY' || row.status === 'SUCCESS' || row.status === 'STOP' || row.status === 'FAILED' || row.status === 'CANCEL';
      };
    },
    // 取消排队是否显示
    waitingShow() {
      return function(row) { // eslint-disable-line
        return row.status === 'WAITING';
      };
    },
    // 终止按钮是否显示
    stopShow() {
      return function(row) { // eslint-disable-line
        return row.status === 'CREATING' || row.status === 'RUNNING' || row.status === 'PENDING';
      };
    },
    // 重启按钮是否显示
    restartShow() {
      return function(row) { // eslint-disable-line
        return row.status === 'STOP';
      };
    }
  },
  methods: {
    statusFormatter(row, i, v) {
      const type = {
        enable: '可用',
        unable: '禁用'
      };
      const h = this.$createElement;
      const dom = h('span', { class: `status ${v}` }, type[v]);
      return dom;
    },
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    },
    // 获取列表
    getDataList() {
      const data = {
        limit: this.limit,
        page: this.page,
        q: this.search
      };
      TFservingService.list(this.space.id, data).then((res) => {
        this.dataList = res.data;
        this.totalCount = res.total_count;
      });
    },
    // 跳转详情页
    goToServingDetail(servingId) {
      this.$router.push({
        name: 'ServingDetail',
        params: {
          id: servingId,
        },
      });
    },
    // 新增资源规格管理
    openCreateServing() {
      this.editType = 'create';
      this.itemData = {};
      this.$refs.servingDialog.show();
    },
    // 关闭资源规格管理
    close() {
      this.searchData();
    },
    reset(v) {
      if (!v) {
        this.searchData();
      }
    },
    searchData() {
      this.limit = 10;
      this.page = 1;
      this.getDataList();
    },
    deleteConfirm(row) {
      this.$confirm(`是否确定删除模型服务${row.name}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        TFservingService.delete(this.space.id, row.id).then(() => {
          this.$message({
            showClose: true,
            message: '删除成功！',
            type: 'success'
          });
          this.searchData();
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // 训练配置
    goToSetting(row) {
      this.selectedRow = row;
      this.$refs.workbenchDialog.show();
    },
    // 创建配置
    createSetting(data) {
      const newData = {
        container_resource_json: {
          cpu: data.cpu,
          gpu: data.gpu,
          memory: data.memory,
        },
      };
      TFservingService.createWorkbench(this.space.id, this.selectedRow.id, newData).then(() => {
        this.$message({
          showClose: true,
          message: '模型服务配置成功',
          type: 'success'
        });
        this.getDataList();
      });
    },
    // 任务终止
    stopTrain(row) {
      TFservingService.stop(this.space.id, row.id).then(() => {
        this.$message({
          showClose: true,
          message: '任务终止成功',
          type: 'success'
        });
        this.getDataList();
      });
    },
    // 取消排队
    cancelTrain(row) {
      TFservingService.cancel(this.space.id, row.id).then(() => {
        this.$message({
          showClose: true,
          message: '任务取消排队成功',
          type: 'success'
        });
        this.getDataList();
      });
    },
     restartTrain(row) {
      TFservingService.restart(this.space.id, row.id).then(() => {
        this.$message({
          showClose: true,
          message: '任务重启成功',
          type: 'success'
        });
        this.getDataList();
      });
    },
    // pagesize修改
    handleSizeChange(pageSize) {
      this.limit = pageSize;
      this.handleCurrentChange(this.page);
    },
    // 分页跳转
    handleCurrentChange(page) {
      this.page = page;
      this.getDataList();
    }
  }
};
