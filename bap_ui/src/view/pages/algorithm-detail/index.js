import { get } from 'vuex-pathify';
import Vue from 'vue';
import { cloneDeep } from 'lodash';
import FileImage from '../dataset/components/fileImage.vue';
// dialogs
import CreateWorkbench from '../dialogs/create-workbench.vue';
import UserVersion from '../dialogs/user-algorithm-version.vue';
import CreateTrain from '../dialogs/create-train.vue';

// api
import AlgorithmService from '@/services/algorithm-new.service';
import DatasetService from '@/services/dataset.service';
import ProjectService from '@/services/project.service';
import TrainService from '@/services/train.service';
import tools from '@/tools';

export default {
  name: 'ProjectDetail',

  data() {
    const statusList = [{
      code: 'READY',
      name: '等待创建',
      icon: 'icon-stop'
    }, {
      code: 'WAITING',
      name: '排队中',
      icon: 'icon-stop'
    }, {
      code: 'CREATING',
      name: '创建中',
      icon: 'icon-running'
    }, {
      code: 'PENDING',
      name: '资源不足',
      icon: 'icon-warning'
    }, {
      code: 'RUNNING',
      name: '运行中',
      icon: 'icon-running'
    }, {
      code: 'STOP',
      name: '已终止',
      icon: 'icon-stop'
    }, {
      code: 'CANCEL',
      name: '放弃排队',
      icon: 'icon-stop'
    }, {
      code: 'SUCCESS',
      name: '已完成',
      icon: 'icon-success'
    }, {
      code: 'FAILED',
      name: '已失败',
      icon: 'icon-error'
    }];
    return {
      algorId: '',
      spaceId: '',
      // 算法详情
      algorDetail: '',
      // 工作台详情
      workbenchDetail: {},
      // 版本数据
      versionsData: [],
      currentPageData: [],
      // 默认版本名称
      defaultVersionName: '',
      editType: 'create',
      // 工作台弹层数据
      workPopupData: {
        frameList: [],
        datasetList: [],
      },
      // 资源配置
      resourceData: {},
      // 训练弹层数据
      trainPopupData: {
        isShow: false,
        defCommand: '',
        datasetList: [],
        projectList: [],
        resourceList: [],
        priorityList: [],
      },
      // 当前选中版本id
      trainVersion: '',
      algorithmTotal: 0,
      curPage: 1,
      pageSize: 10,
      emptyText: '暂无数据',
      // 定时器
      timer: null,
      newProjectInfo: '',
      tree: [],
      defaultProps: {
        children: 'children',
        label: 'label'
      },
      urlList: [],
      search: '',
      checkNode: '',
      curStatus: '',
      statusList
    };
  },

  components: {
    CreateWorkbench,
    UserVersion,
    CreateTrain,
    FileImage
  },

  computed: {
    ...get('space/*'),
    timeLineHeight() {
      return this.timeLineData.length * 70;
    },
    type_name() {
      return this.type === 'task' ? '任务式开发' : 'NoteBook';
    },
    baseUrl() {
      if (window.location.hostname === 'localhost') {
        return process.env.VUE_APP_API_URL;
      }
      const localNetPath = tools.utils.getLocalNetPath();
      return window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin; // eslint-disable-line
    },
    statusName() {
      const list = this.statusList.find(item => item.code === this.workbenchDetail.workbench_status);
      return list ? list.name : '';
    },
    statusIcon() {
      const list = this.statusList.find(item => item.code === this.workbenchDetail.workbench_status);

      return list ? list.icon : '';

    }
  },

  created() {
    this.$_unitDate = Vue.filter('unix_date');
    this.init();
  },

  beforeDestroy() {
    clearInterval(this.timer);
  },

  methods: {
    async init() {
      this.type = this.$route.params.type;
      this.algorId = this.$route.params.id;
      this.spaceId = this.space.id;
      await this.getAlogrDetail();// 获取算法详情
      if (this.type === 'notebook') {
        this.getWorkbenchDetail(false);// 获取工作台详情
        this.getAlogrVersion();// 获取算法版本列表
      } else {
        await this.getDir();// 获取目录文件
        this.checkNode = this.tree[0] ? this.tree[0].label : '';
        this.getDirFile();
      }

      // this.getDefaultAlgoVersionName();// 获取算法发版默认名称
      // this.getFrameList();// 获取框架列表
      // this.getInfoForCreate();// 创建训练的对话框需要一系列信息需要调取接口
    },
    async getDir() {
      const data = await AlgorithmService.getDir(this.spaceId, this.algorId);
      this.tree = data.data;
    },
    // 创建训练的对话框需要一系列信息需要调取接口
    getInfoForCreate() {
      this.getDatasetList();// 获取数据集列表
      this.getProjectList(); // 获取项目列表
      this.getPriorityList();// 获取优先级列表
    },
    // 获取项目列表
    getProjectList() {
      ProjectService.list(this.spaceId).then((res) => {
        if (res) {
          this.trainPopupData.projectList = res;
        }
      });
    },
    // 获取框架列表
    getFrameList() {
      AlgorithmService.getFrame(this.spaceId).then((res) => {
        if (res) {
          this.workPopupData.frameList = res;
        }
      });
    },
    // 获取数据集列表
    getDatasetList() {
      DatasetService.list(this.spaceId).then((res) => {
        if (res) {
          this.workPopupData.datasetList = res;
          this.trainPopupData.datasetList = res;
        }
      });
    },
    // 获取优先级列表
    getPriorityList() {
      TrainService.getPriority(this.spaceId).then((res) => {
        this.trainPopupData.priorityList = res;
      });
    },
    // 获取算法详情
    async getAlogrDetail() {
      const res = await AlgorithmService.getDetail(this.spaceId, this.algorId);
      this.algorDetail = res.data || {};
    },
    // 获取工作台详情
    getWorkbenchDetail(flag = true) {
      if (!this.algorDetail.workbench_id) {
        this.workbenchDetail = {};
        return;
      }
      AlgorithmService.getWorkbench(this.spaceId, this.algorId, this.algorDetail.workbench_id).then((res) => {
        if (res) {
          this.workbenchDetail = res.data;
          console.log(this.workbenchDetail, 88);
          clearInterval(this.timer);
          // if (this.workbenchDetail.workbench_status === 'WAITING' || this.workbenchDetail.workbench_status === 'PENDING') {
          flag && this.WorkbenchStatus(res.data.workbench_status);
          // }
          //  else if (res.workbench_status === 'insufficient') {
          //   this.$message({
          //     showClose: true,
          //     message: '请关闭空闲的算法工作台！',
          //     type: 'warning'
          //   });
          // }
        }
      });
    },
    // 获取算法版本列表
    getAlogrVersion() {
      const data = {
        limit: this.pageSize,
        page: this.curPage,
        q: this.search,
        space_id: this.space.id,
        algorId: this.algorId
      };
      AlgorithmService.getVersions(data).then((res) => {
        if (res) {
          this.versionsData = res.data;
          this.algorithmTotal = res.total_count;
        }
      });
    },

    // 获取算法发版默认名称
    getDefaultAlgoVersionName() {
      AlgorithmService.getDefaultVersion(this.spaceId, this.algorId).then((res) => {
        if (res) {
          this.defaultVersionName = String(res.tag);
        }
      });
    },

    // 打开创建训练弹层
    openCreateTrain(version) {
      this.trainVersion = version;
      this.trainPopupData.defCommand = version.framework.command;
      this.trainPopupData.isDistributed = version.framework.is_distributed;
      this.$refs.trainDialog.show();
    },
    // 关闭创建训练弹层
    closerTrain() {
      // this.trainPopupData.defCommand = '';
    },
    // 判断业务流程
    checkCreateTrainFlow(data) {
      // this.newProjectInfo = data;
      // this.newProjectInfo.newName = data.name;
      // this.newProjectInfo.newDataId = data.dataset_id;
      // this.newProjectInfo.cpu = data.container_configuration.cpu;
      // this.newProjectInfo.gpu = data.container_configuration.gpu;
      // this.newProjectInfo.memory = data.container_configuration.memory;
      // if (data.project_source_id === '0') {
      //   this.createTrain();
      // } else {
      //   this.createProject();
      // }
      console.log(data);
    },
    // 新建项目
    createProject() {
      const project = {
        name: this.newProjectInfo.project_name,
        description: '',
      };
      ProjectService.create(this.spaceId, project).then((res) => {
        this.newProjectInfo.project_id = res.id;
        this.createTrain();
      });
    },
    // 创建并运行训练
    createTrain() {
      const {
        newDataId,
        newName,
        project_id,
        priority_name,
        container_number,
        cpu,
        gpu,
        memory,
        action,
      } = this.newProjectInfo;
      const data = {
        name: newName,
        dataset_id: newDataId,
        algorithm_id: this.algorId,
        algorithm_version_id: this.trainVersion.id,
        dataset_file_path: '/dataset',
        output_result_path: '/result',
        run_command: this.newProjectInfo.run_command,
        action: action, // save: 保存操作； run: 运行操作
        container_configuration: {
          cpu: cpu,
          gpu: gpu,
          memory: memory,
        },
        container_number: container_number,
        framework_id: this.trainVersion.framework_id, // 用户选择版本后该参数固定
        priority_name: priority_name, // 优先级
        gpu_share: false,
      };
      TrainService.create(this.space.id, project_id, data).then(() => {
        this.$message({
          showClose: true,
          message: '训练创建成功！',
          type: 'success'
        });
        this.$router.push({
          name: 'ProjectDetail',
          params: {
            id: project_id,
          },
        });
      });
    },
    // 转换时间戳
    dateFormat(row) {
      return this.$_unitDate(row.created_at);
    },
    // 打开自定义算法弹层
    openUserVersion() {
      if (this.workbenchDetail.workbench_status === 'RUNNING') {
        this.$refs.userVersionDialog.show();
      } else {
        this.$message({
          showClose: true,
          message: '工作台未启动！',
          type: 'warning'
        });
      }
    },
    // 关闭版本弹层
    closerVersion() {
      this.defaultVersionName = '';
      // this.getDefaultAlgoVersionName();
    },
    // 自定义发布算法版本
    userAlogrVersion(data) {
      if (this.workbenchDetail.workbench_status === 'RUNNING') {
        this.pushAlogrithmFun(data);
      }
    },
    // 默认发布算法版本
    // pushAlogrVersion() {
    //   if (this.workbenchDetail.status === 'RUNNING') {
    //     this.$confirm('发布当前算法版本？', '发布算法', {
    //       confirmButtonText: '确定',
    //       cancelButtonText: '取消',
    //       type: 'warning',
    //     }).then(() => {
    //       this.pushAlogrithmFun();
    //     }).catch(() => {
    //       console.log('操作已取消');
    //     });
    //   } else {
    //     this.$message({
    //       showClose: true,
    //       message: '工作台未启动！',
    //       type: 'warning'
    //     });
    //   }
    // },
    pushAlogrithmFun(data) {
      const params = data || {};
      AlgorithmService.pushVersions(this.spaceId, this.algorId, params).then((res) => {
        if (res) {
          this.searchData();
          this.$message({
            showClose: true,
            message: '发布成功！',
            type: 'success'
          });
          // this.getDefaultAlgoVersionName();
        }
      });
    },
    // 删除算法版本
    deleteAlogrVersionConfirm(versionId) {
      this.$confirm('删除当前算法版本？', '删除版本', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        closeOnClickModal: false,
        type: 'warning',
      }).then(() => {
        this.deleteAlogrVersion(versionId);
      }).catch(() => {
        console.log('操作已取消');
      });
    },
    deleteAlogrVersion(versionId) {
      AlgorithmService.deleteVersions(this.spaceId, this.algorId, versionId).then((res) => {
        if (res) {
          this.searchData();
          this.$message({
            showClose: true,
            message: '删除成功！',
            type: 'success'
          });
          // this.getDefaultAlgoVersionName();
        }
      });
    },
    async download(versionId) {
      const r = await AlgorithmService.download(this.spaceId, this.algorId, versionId);
      const url = `${this.baseUrl}${r.data.url}`;
      console.log(r, 888);
      window.open(url);
    },
    // 打开配置工作台弹层
    openWorkbenchConfig() {
      this.editType = 'create';
      this.$refs.workbenchDialog.show();
    },
    // 关闭配置工作台弹层
    closeWorkbenchConfig() {
      this.resourceData = {};
    },
    // 更新工作台弹层
    updateWorkbenchConfirm() {
      this.editType = 'edit';
      this.resourceData = this.workbenchDetail;
      this.$refs.workbenchDialog.show();
    },
    // 更新工作台资源配置
    updateResourceConfig(data) {
      const params = {
        container_configuration: {
          cpu: data.cpu,
          gpu: data.gpu,
          memory: data.memory,
        },
      };
      AlgorithmService.updateResource(this.spaceId, this.algorId, params).then((res) => {
        if (res) {
          this.getWorkbenchDetail();
          this.$message({
            showClose: true,
            message: '资源配置更新成功！',
            type: 'success'
          });
        }
      });
    },
    // 配置工作台
    createWorkbenchConfig(data) {
      const newData = {
        container_resource_json: {
          cpu: data.cpu,
          gpu: data.gpu,
          memory: data.memory,
        },
      };
      AlgorithmService.createWorkbench(this.spaceId, this.algorId, newData).then(async(res) => {
        if (res) {
          await this.getAlogrDetail();// 获取算法详情
          this.getWorkbenchDetail();
        }
      });
    },
    // 重启工作台
    resetCreateWorkbench() {
      this.updateWorkbenchStatus('RUNNING');
    },
    // 工作台启动中提示信息
    WorkbenchStatus(status) {
      let message;
      switch (status) {
        case 'CREATING':
          message = {
            showClose: true,
            message: '任务创建中！',
            type: 'success'
          };
          break;
        case 'READY':
          message = {
            showClose: true,
            message: '准备创建！',
            type: 'success'
          };
          break;
        case 'WAITING':
          message = {
            showClose: true,
            message: '排队中',
            type: 'warning'
          };
          break;
        case 'PENDING':
          message = {
            showClose: true,
            message: '资源不足',
            type: 'warning'
          };
          break;
        case 'RUNNING':
          message = {
            showClose: true,
            message: '任务运行中！',
            type: 'success'
          };
          clearInterval(this.timer);
          break;
        case 'FAILED':
          message = {
            showClose: true,
            message: '任务失败！',
            type: 'error'
          };
          clearInterval(this.timer);
          break;
        case 'CANCEL':
            message = {
            showClose: true,
            message: '任务已删除',
            type: 'warning'
          };
          clearInterval(this.timer);
          break;
        case 'STOP':
            message = {
            showClose: true,
            message: '任务终止',
            type: 'warning'
          };
          clearInterval(this.timer);
          break;
        default:
          message = {};
          break;
      }
      if (this.curStatus !== status) {
        this.$message(message);
      }
      this.curStatus = status;


      if (status === 'WAITING' || status === 'CREATING' || status === 'PENDING') {
        this.timer = setInterval(() => {
            this.getWorkbenchDetail();
        }, 3000);
      }
    },
    // 打开工作台
    startWorkbench() {
      // AlgorithmService.getWorkbench(this.spaceId, this.algorId).then((res) => {
      //   this.workbenchDetail = res;
        let jupyterUrl = this.workbenchDetail.jupyter_url;
        // 判断当前url是否完整
        if (jupyterUrl.search('^((https|http)://)') === -1) {
          const localNetPath = tools.utils.getLocalNetPath();
          const originUrl = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin // eslint-disable-line
          jupyterUrl = `${originUrl}${jupyterUrl}`;
        }
        // 一般为当前主机ip
        if (jupyterUrl) {
          window.open(jupyterUrl, '_blank');
        } else {
          this.$message({
            showClose: true,
            message: `工作台状态准备中！`,
            type: 'success'
          });
        }
      // });
    },
    // 关闭工作台
    closeWorkbenchConfirm() {
      this.$confirm('您确定关闭当前工作台吗？', '关闭工作台', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        closeOnClickModal: false,
        type: 'warning',
      }).then(() => {
        this.updateWorkbenchStatus('stop');
      }).catch(() => {
        console.log('操作已取消');
      });
    },
    // 更新工作台状态
    updateWorkbenchStatus(status) {
      // status 'stop' 停止工作台  ‘running’ 重新启动工作台
      // let url;
      // if (status === 'stop') {
      //   url = AlgorithmService.closeWorkbench;
      // }
      AlgorithmService.closeWorkbench(this.spaceId, this.algorId, this.algorDetail.workbench_id).then(async(res) => {
        if (res) {
          await this.getAlogrDetail();// 获取算法详情
          this.getWorkbenchDetail();
          if (status === 'stop') {
            this.$message({
              showClose: true,
              message: '工作台已关闭！',
              type: 'warning'
            });
          } else {
            this.$message({
              showClose: true,
              message: '工作台启动成功！',
              type: 'success'
            });
          }
        }
      });
    },
    // 更新命令
    editCommand(str) {
      AlgorithmService.updateWorkbench(this.spaceId, this.algorId, this.algorDetail.workbench_id, str).then((res) => {
        if (res) {
          this.getWorkbenchDetail();
          // this.$message({
          //   showClose: true,
          //   message: '更新成功！',
          //   type: 'success'
          // });
        }
      });
    },
    reset(v) {
      if (!v) {
        this.searchData();
      }
    },
    searchData() {
      this.limit = 10;
      this.curPage = 1;
      if (this.type === 'notebook') {
        this.getAlogrVersion();
      } else {
        this.getDirFile();
      }

    },
    goProjectList() {
      this.$router.push({
        name: 'ProjectList'
      });
    },
    async getDirFile() {
      const temp = await AlgorithmService.getDirFile(this.spaceId, this.algorId, this.checkNode, this.search);
      this.urlList = temp.data || [];
    },
    handleNodeClick(node, dom) {
      // if (!data.children.length) {

      let path = cloneDeep(dom);
      const pathList = [];
      while (path.level > 0) {
        pathList.unshift(path.data.label);
        path = path.parent;
      }
      const file = pathList.join('/');

      this.checkNode = file;
      this.getDirFile();
      // }
    },
    handleCurrentChange(page) {
      this.curPage = page;
      this.getAlogrVersion();
    },
    // 返回列表页
    goBack() {
      this.$router.go(-1);
    },
    gotoEditor(item) {
      window.localStorage.setItem('DAP_EDITOR_PATH', this.checkNode);
      this.$router.push({
        name: 'AlgorithmEditor',
        params: {
          algorId: this.algorId,
          breadLabel: item
        }
      });
    }
  },
};
