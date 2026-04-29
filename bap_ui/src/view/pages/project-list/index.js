import { get } from 'vuex-pathify';
import CreateWorkbench from '../dialogs/create-workbench.vue';
// api
import ProjectService from '@/services/project.service';
// dialogs
import CreateProject from '../dialogs/create-project.vue';

export default {
  name: 'ProjectList',
  components: {
    CreateWorkbench,
    CreateProject,
  },
  data() {
    return {
      projects: [],
      isCreateShow: false,
      editType: 'create',
      spaceId: '',
      projectCount: 0,
      page: 1,
      limit: 10,
      project_type: '',
      emptyText: '暂无数据',
      search: '',
      selectedRow: {},
      listTimer: null,
      projectType: [
        { label: '所有类型', value: '' },
        { label: '任务式开发', value: 'task' },
        { label: 'NoteBook', value: 'notebook' },
        { label: '可视化开发', value: 'visualization' },
      ]
    };
  },
  created() {
    this.getDataList();
    // 轮询状态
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
        const status = row.running_status;
        return status === 'READY';
      };
    },
    // 删除按钮是否显示
    deleteShow() {
      return function(row) { // eslint-disable-line
        const status = row.running_status;
        return status === 'READY' || status === 'SUCCESS' || status === 'STOP' || status === 'FAILED' || status === 'CANCEL';
      };
    },
    // 取消排队是否显示
    waitingShow() {
      return function(row) { // eslint-disable-line
        const status = row.running_status;
        return status === 'WAITING';
      };
    },
    // 终止按钮是否显示
    stopShow() {
      return function(row) { // eslint-disable-line
        const status = row.running_status;
        return status === 'CREATING' || status === 'RUNNING';
      };
    }
  },

  methods: {
    // dialogs control
    openCreProject() {
      this.editType = 'create';
      this.isCreateShow = true;
    },
    // 关闭
    closeOperateDialog(flag) {
      this.isCreateShow = false;
      flag && this.getDataList();
    },

    // 获取训练任务列表
    getDataList() {
      const data = {
        limit: this.limit,
        page: this.page,
        keyword: this.search,
        project_type: this.project_type
      };
      ProjectService.list(this.space.id, data).then((res) => {
        this.projects = res.data;
        this.projectCount = res.total_count;
      });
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

    // 删除项目
    deleteConfirm(item) {
      this.$confirm(`是否确定删除训练任务${item.name}？`, '删除训练任务', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
        closeOnClickModal: false,
      }).then(() => {
        ProjectService.delete(this.space.id, item.id).then(() => {
          this.$message({
            showClose: true,
            message: '训练任务删除成功！',
            type: 'success'
          });
          this.getDataList();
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
    createSetting(info) {
      ProjectService.trainsSetting(this.space.id, this.selectedRow.id, info).then(() => {
        this.$message({
          showClose: true,
          message: '训练任务配置成功',
          type: 'success'
        });
        this.getDataList();
      });
    },
    // 任务终止
    stopTrain(row) {
      ProjectService.stopTrains(this.space.id, row.id).then(() => {
        this.$message({
          showClose: true,
          message: '训练任务终止成功',
          type: 'success'
        });
        this.getDataList();
      });
    },
    // 取消排队
    cancelTrain(row) {
      ProjectService.cancelTrains(this.space.id, row.id).then(() => {
        this.$message({
          showClose: true,
          message: '训练任务取消排队成功',
          type: 'success'
        });
        this.getDataList();
      });
    },
    // 跳转详情页
    goToProjectDetail(trainId) {
      this.$router.push({
        name: 'TrainDetail',
        params: {
          id: trainId,
        },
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
  },
};
