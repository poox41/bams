import { get } from 'vuex-pathify';

// mixins
import DataProcessMixin from '@/view/mixins/dataProcess';

// dialogs
import CreateTrain from '../dialogs/create-train.vue';

// api
import AlgorithmService from '@/services/algorithm.service';
import DatasetService from '@/services/dataset.service';
import ProjectService from '@/services/project.service';
import TrainService from '@/services/train.service';

export default {
  name: 'ProjectDetail',

  mixins: [DataProcessMixin],

  components: {
    CreateTrain,
  },

  data() {
    return {
      spaceId: '',
      creTraShow: false,
      project: '',
      avatarUrl: '',
      activeName: 'train',
      trains: [],
      trainsCount: 0,
      curPage: 1,
      pageSize: 10,
      currentPageData: [],
      emptyText: '暂无数据',
      timeLineData: [],
      popupData: {
        isShow: true,
        datasetList: [],
        algorithmList: [],
        resourceList: [],
        priorityList: [],
      },
    };
  },


  computed: {
    ...get('space/*'),
  },

  created() {
    this.init();
  },

  beforeDestroy() {
    clearInterval(this.listTimer);
  },

  methods: {
    init() {
      this.spaceId = this.space.id;
      this.getProjectDetail();
      this.getTrainList();
      this.getInfoForCreate();
    },

    // 创建训练的对话框需要一系列信息需要调取接口
    getInfoForCreate() {
      this.getDatasetList();
      this.getReleasedAlgoList();
      this.getPriorityList();
    },

    // 获取数据集列表
    getDatasetList() {
      DatasetService.list(this.spaceId).then((res) => {
        if (res) {
          this.popupData.datasetList = res;
        }
      });
    },

    // 获取配置列表
    getResourceList() {
      AlgorithmService.getResource(this.spaceId).then((res) => {
        if (res) {
          this.popupData.resourceList = res;
        }
      });
    },

    // 获取已经发版的算法列表
    getReleasedAlgoList() {
      const newData = {
        has_released: true,
      };
      AlgorithmService.listReleased(this.spaceId, newData).then((res) => {
        this.popupData.algorithmList = res;
      });
    },

    // 获取优先级列表
    getPriorityList() {
      TrainService.getPriority(this.spaceId).then((res) => {
        this.popupData.priorityList = res;
      });
    },

    // 以下几个方法用于加工展示在表格里的数据
    // 加工创建时间 -- 转换时间戳
    dateFormat(row) {
      return this.$_unitDate(row.created_at);
    },
    // 加工运行时长 -- 将秒转化成分钟
    // 需求：运行时间是1s也按1分钟算，如果保存了训练未执行（此时状态为waiting）按0分钟算。
    durationFormat(row) {
      let time = 0;
      time = Math.ceil(Number(row.running_time) / 60);
      return `${time}min`;
    },

    // 总时长（以前运行时间+正在运行时间）
    totalTimeFormat(row) {
      let preTotalTime = 0;
      const runningTime = Math.ceil(Number(row.running_time) / 60);
      if (row.assess_time_list.length === 0) {
        preTotalTime = runningTime;
        return `${preTotalTime}min`;
      }
      row.assess_time_list.forEach((item) => {
        preTotalTime += item;
      });
      preTotalTime = Math.ceil(Number(preTotalTime) / 60) + runningTime;
      return `${preTotalTime}min`;
    },

    // dialogs control
    openCreateTrain() {
      this.$refs.trainDialog.show();
    },

    // 打开结果
    openResult(row, index, type) { // eslint-disable-line
      this.$router.push({
        name: 'TrainDetail',
        params: {
          trainId: row.id,
          projectId: this.$route.params.id,
          type: type,
        },
      });
    },

    getProjectDetail() {
      const { id } = this.$route.params;
      ProjectService.get(this.space.id, id).then((res) => {
        this.project = res;
        // 时间线数据处理
        if (res.time_line_list) {
          const timeLineOrigin = res.time_line_list;
          timeLineOrigin.forEach((item) => {
            if (item.event === 'failed') {
              item.event = 'run'; // eslint-disable-line
              item.status = 'fail'; // eslint-disable-line
            } else {
              item.status = 'success'; // eslint-disable-line
            }
            item.event = this.filterTimelineOperation(item.event); // eslint-disable-line
            item.content = `${item.user} ${item.event}了 ${item.train_name}训练`; // eslint-disable-line
          });
          this.timeLineData = timeLineOrigin;
        }
      });
    },

    // 后端返回操作字段为英文，前端需要对照成中文
    filterTimelineOperation(text) {
      let outputText = '';
      if (text === 'save') {
        outputText = '保存';
      } else if (text === 'run') {
        outputText = '运行';
      } else if (text === 'stop') {
        outputText = '停止';
      } else if (text === 'complete') {
        outputText = '完成';
      } else if (text === 'failed') {
        outputText = '失败';
      } else if (text === 'delete') {
        outputText = '删除';
      }
      return outputText;
    },

    // 获取训练列表
    getTrainList() {
      const { id } = this.$route.params;
      TrainService.list(this.space.id, id).then((res) => {
        this.trains = res;
        this.trainsCount = res.length;
        this.handleCurrentChange(1);
        this.refreshTrainList();
      });
    },

    // 如果有训练处于running状态，要定时刷新
    refreshTrainList() {
      clearInterval(this.listTimer);
      const runningItem = this.trains.find(item => item.running_status === 'running');
      const stoppingItem = this.trains.find(item => item.running_status === 'stopping');
      const creatingItem = this.trains.find(item => item.running_status === 'creating');
      const pendingItem = this.trains.find(item => item.running_status === 'pending');
      if (runningItem || stoppingItem || creatingItem || pendingItem) {
        this.listTimer = setInterval(() => {
          this.getTrainList();
          this.refreshTrainList();
        }, 5000);
      }
    },

    // 创建并运行训练
    createTrail(train) {
      const { id } = this.$route.params;
      const {
        dataset_id,
        name,
        framework_id,
        priority_name,
        container_number,
        container_configuration,
        action,
        run_command,
        algorithm_version_id,
        algorithm_id,
      } = train;
      const data = {
        name: name,
        dataset_id: dataset_id,
        algorithm_id: algorithm_id,
        algorithm_version_id: algorithm_version_id,
        dataset_file_path: '/dataset',
        output_result_path: '/output',
        run_command: run_command,
        action: action, // save: 保存操作； run: 运行操作
        container_configuration: container_configuration,
        container_number: container_number,
        framework_id: framework_id, // 用户选择版本后该参数固定
        priority_name: priority_name, // 优先级
        gpu_share: false,
      };
      TrainService.create(this.space.id, id, data).then(() => {
        this.$message({
          showClose: true,
          message: '训练创建成功！',
          type: 'success'
        });
        this.getTrainList();
      });
    },

    // 删除训练
    deleteTrain(item) { // eslint-disable-line
      const { id } = this.$route.params;
      this.$confirm(`您确定删除训练 [${item.name}] 吗？`, '删除训练', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
        closeOnClickModal: false,
      }).then(() => {
        TrainService.delete(this.space.id, id, item.id).then(() => {
          this.getTrainList();
          this.$message({
            showClose: true,
            message: '训练删除成功！',
            type: 'success'
          });
        });
      }).catch(() => {
        // this.$message({
        //   type: 'info',
        //   message: '已取消删除'
        // });
      });
    },

    // 提升优先级
    updatePriority(row) {
      const trainId = row.id;
      const { id } = this.$route.params;
      const train = {
        name: row.name,
        dataset_id: row.dataset_id,
        algorithm_id: row.algorithm_id,
        algorithm_version_id: row.algorithm_version_id,
        dataset_file_path: '/dataset',
        output_result_path: '/output',
        run_command: row.run_command,
        action: 'run',
        container_configuration: row.container_configuration,
        container_number: row.container_number,
        framework_id: row.framework_id,
        priority_name: 'dap-high-priority', // 固定高优先级
        gpu_share: row.gpu_share,
      };
      TrainService.delete(this.space.id, id, trainId).then(() => {
        TrainService.create(this.space.id, id, train).then(() => {
          this.$message({
            showClose: true,
            message: '优先级更新成功！',
            type: 'success'
          });
          this.getTrainList();
        });
      });
    },
    // 更新训练状态
    updateTrain(row, index) { // eslint-disable-line
      const trainId = row.id;
      const { id } = this.$route.params;
      const action = this.filterStatus(row.running_status);
      const operationText = this.filterOperation(row.running_status);
      this.$confirm(`您确定${operationText}该训练吗？`, `${operationText}训练`, {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
        closeOnClickModal: false,
      }).then(() => {
        TrainService.update(this.space.id, id, trainId, action).then(() => {
          this.$message({
            showClose: true,
            message: `训练${operationText}中！`,
            type: 'success'
          });
          this.getTrainList();
        });
      });
    },

    // 过滤按钮的状态
    filterStatus(status) {
      return status === 'running' ? { action: 'stop' } : status === 'failed' ? { action: 'restart' } : { action: 'run' };
    },

    // 识别用户要做的操作
    filterOperation(status) {
      return status === 'running' ? '停止' : status === 'stopping' ? '重启' : '运行';
    },

    // 返回列表页
    goBack() {
      this.$router.go(-1);
    },

    // 获取算法名称-从路径截取
    getAlgorName(str) {
      return str.match(/algorithm\/(\S*)\/version/)[1];
    },

    // 转换时间戳
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    },

    // 转换时间戳
    updateDateFormat(row) {
      return this.$_unitDate(row.updated_at);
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
      return this.trains.slice(arr[0], arr[1]);
    },
  },
};
