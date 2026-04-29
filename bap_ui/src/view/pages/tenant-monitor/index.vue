<!--
 * @Description: 租户监控
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-14 12:30:48
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-17 15:17:52
 * @LastEditTime: 2022-05-17 15:16:20
-->
<template>
  <div class="tenant-monitor">
    <div class="monitor-total-show">
      <div class="monitor-header">
        <div class="text">资源总览</div>
        <div v-if="pageTo === 'TenantMonitor'">
          <span>切换项目组： &nbsp;&nbsp;</span>
          <el-cascader size="small" v-model="spaceName" :options="spacesList" :props="setting" @change="changeSpace"></el-cascader>
        </div>
      </div>
      <div class="indicators-show">
        <!-- eslint-disable -->
        <Indicators title="CPU 资源" :use="`已占用 ${resourceOverview.used_cpu} 核`" :total="`使用率 ${Number(resourceOverview.cpu) ? ((Number(resourceOverview.used_cpu) / Number(resourceOverview.cpu) * 100).toFixed(2)) : 0 }%，共 ${resourceOverview.cpu} 核`" :prectentageTwpMsg="`可用 ${Number(resourceOverview.cpu) - Number(resourceOverview.used_cpu)} 核`" :percentage="Number(resourceOverview.cpu) ? Number((Number(resourceOverview.used_cpu) / Number(resourceOverview.cpu) * 100).toFixed(2)) : 0" />
        <Indicators title="GPU 资源" :use="`已占用 ${resourceOverview.used_gpu} 张`" :total="`使用率 ${Number(resourceOverview.gpu) ? ((Number(resourceOverview.used_gpu) / Number(resourceOverview.gpu) * 100).toFixed(2)) : 0 }%，共 ${resourceOverview.gpu} 张`" :prectentageTwpMsg="`可用 ${Number(resourceOverview.gpu) -Number(resourceOverview.used_gpu)} 张`" :percentage="Number(resourceOverview.gpu) ? Number((Number(resourceOverview.used_gpu) / Number(resourceOverview.gpu) * 100).toFixed(2)) > 100 ? 100 : Number((Number(resourceOverview.used_gpu) / Number(resourceOverview.gpu) * 100).toFixed(2)) : 0" />
        <Indicators title="Memory 资源" :use="`已占用 ${resourceOverview.used_memory} G`" :total="`使用率 ${Number(resourceOverview.memory) ? ((Number(resourceOverview.used_memory) / Number(resourceOverview.memory) * 100).toFixed(2)) : 0 }%，共 ${resourceOverview.memory} G`" :prectentageTwpMsg="`可用 ${Number(resourceOverview.memory) -Number(resourceOverview.used_memory)} G`" :percentage="Number(resourceOverview.memory) ? Number((Number(resourceOverview.used_memory) / Number(resourceOverview.memory) * 100).toFixed(2)) : 0" />
        <Indicators title="任务运行数" :isSelf="true" :percentageTwo="Number(resourceOverview.task_count) ? Number(((Number(resourceOverview.task_waiting_count) / (Number(resourceOverview.task_creating_count)+Number(resourceOverview.task_running_count)+Number(resourceOverview.task_waiting_count)) * 100).toFixed(2))) : 0" :use="`运行中 ${resourceOverview.task_running_count} 个`" :prectentageTwpMsg="`排队中 ${resourceOverview.task_waiting_count} 个`" :prectenageThreeMsg="`创建中 ${resourceOverview.task_creating_count} 个`" :percentageThree="Number(resourceOverview.task_count) ? Number(((Number(resourceOverview.task_creating_count) / (Number(resourceOverview.task_creating_count)+Number(resourceOverview.task_running_count)+Number(resourceOverview.task_waiting_count)) * 100).toFixed(2))) : 0" :total="`运行中 ${resourceOverview.task_running_count} 个，排队中 ${resourceOverview.task_waiting_count} 个, 创建中 ${resourceOverview.task_creating_count} 个`" preTwoColor="#BFBFBF" :percentage="Number(resourceOverview.task_count) ? Number(((Number(resourceOverview.task_running_count) /(Number(resourceOverview.task_creating_count)+Number(resourceOverview.task_running_count)+Number(resourceOverview.task_waiting_count)) * 100).toFixed(2))) : 0" />
        <Indicators :isSelf="true" title="任务完成数" :use="`已完成 ${resourceOverview.task_success_count} 个`" :total="`完成率 ${(Number(resourceOverview.task_success_count) + Number(resourceOverview.task_failed_count)) ? ((Number(resourceOverview.task_success_count) / (Number(resourceOverview.task_success_count) + Number(resourceOverview.task_failed_count)) * 100).toFixed(2)) : 0 }%，共 ${Number(resourceOverview.task_success_count) + Number(resourceOverview.task_failed_count)} 个`" :prectentageTwpMsg="`失败 ${resourceOverview.task_failed_count} 个`" color="#18B073" preTwoColor="#FF4D4F" :percentage="(Number(resourceOverview.task_success_count) + Number(resourceOverview.task_failed_count)) ? Number(((Number(resourceOverview.task_success_count) / (Number(resourceOverview.task_success_count) + Number(resourceOverview.task_failed_count)) * 100).toFixed(2))) : 0" :percentageTwo="(Number(resourceOverview.task_success_count) + Number(resourceOverview.task_failed_count)) ? Number(((Number(resourceOverview.task_failed_count) / (Number(resourceOverview.task_success_count) + Number(resourceOverview.task_failed_count)) * 100).toFixed(2))) : 0" />
      </div>
    </div>
    <div class="text manage-title ">任务管理列表</div>
    <div class="table_list table-content">
      <div class="content-search">
        <el-form class="search-form" :model="searchForm" label-width="76px" ref="form" @submit.native.prevent>
          <el-form-item label="任务类型">
            <el-select v-model="searchForm.task_type" size="small" clearable>
              <el-option v-for="(item, index) in taskType" :key="index" :label="item.name" :value="item.type">
              </el-option>
            </el-select>
          </el-form-item>
          <el-form-item label="任务状态">
            <el-select v-model="searchForm.task_status" size="small" clearable>
              <el-option v-for="(item, index) in taskStatusArr" :key="index" :label="item.name" :value="item.type">
              </el-option>
            </el-select>
          </el-form-item>
          <el-form-item label="创建人" prop="username">
            <el-input v-model="searchForm.username" placeholder="请输入创建人名称" auto-complete="off" size="small"></el-input>
          </el-form-item>
          <el-form-item label="时间区间" prop="time">
            <el-date-picker v-model="searchForm.time" type="daterange" size="small" unlink-panels range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" :picker-options="pickerOptions">
            </el-date-picker>
          </el-form-item>
        </el-form>
        <div class="btn-operate">
          <el-button size="mini" type="primary" @click="searchData">搜索</el-button>
          <el-button size="mini" @click="resetForm">重置</el-button>
        </div>
      </div>
      <div class="table_module">
        <el-table :data="dataList" :empty-text="emptyText">
          <el-table-column prop="task_name" label="任务名称">
          </el-table-column>
          <el-table-column label="任务类型">
            <template slot-scope="scope">
              <span class="request-url">{{ scope.row.task_type | task_type_filter }}</span>
            </template>
          </el-table-column>
          <el-table-column label="任务状态" width="130">
            <template slot-scope="scope">
              <p class="status-algorithm">
                <i class="newiconfont icon-Dot-01 icon-running icon-item" :class="{'icon-warning': scope.row.task_status === 'PENDING','icon-error': scope.row.task_status === 'FAILED','icon-stop': scope.row.task_status === 'STOP' || scope.row.task_status === 'WAITING', 'icon-success': scope.row.task_status === 'SUCCESS'}"></i>
                <span>{{ scope.row.task_status | train_status_filter }} </span>
                <el-tooltip placement="top" :key="scope.row.task_id" :disabled="scope.row.task_status !== 'FAILED' && scope.row.task_status  !== 'PENDING'" effect="dark" :content="scope.row.task_msg || '-'">
                  <i v-if="scope.row.task_status  === 'FAILED' || scope.row.task_status  === 'PENDING'" class="newiconfont icon-Info icon-failed"></i>
                </el-tooltip>
              </p>
            </template>
          </el-table-column>
          <el-table-column label="资源占用" width="250px">
            <template slot-scope="scope">
              <span>{{ resourceInfo(scope.row.resources_info) }} </span>
            </template>
          </el-table-column>
          <el-table-column prop="user.username" label="创建人"> </el-table-column>
          <el-table-column prop="created_at" label="创建时间" sortable>
            <template slot-scope="scope">
              <span>{{ scope.row.created_at | unix_date }}</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="220">
            <template slot-scope="scope">
              <div class="check_box" v-if="pageTo === 'TenantMonitor'">
                <el-button @click="cancelTrain(scope.row)" type="primary" size="mini" v-if="waitingShow(scope.row)">取消</el-button>
                <el-button @click="stopTrain(scope.row)" type="danger" size="mini" v-if="stopShow(scope.row)">终止</el-button>
                <el-button @click="gotoOrigin(scope.row)" type="primary" size="mini">详情</el-button>
              </div>
              <!-- 资源任务管理带权限 -->
              <div class="check_box" v-else>
                <div v-if="waitingShow(scope.row)">
                  <el-button v-permission:ResourceTaskManagement="'resourcesTask.manage'" @click="cancelTrain(scope.row)" type="primary" size="mini">取消</el-button>
                </div>
                <div v-if="stopShow(scope.row)">
                  <el-button v-permission:ResourceTaskManagement="'resourcesTask.manage'" @click="stopTrain(scope.row)" type="danger" size="mini">终止</el-button>
                </div>
                <div>
                  <el-button v-permission:ResourceTaskManagement="'resourcesTask.manage'" @click="gotoOrigin(scope.row)" type="primary" size="mini">详情</el-button>
                </div>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
    <!-- 分页器 -->
    <div class="pagination" v-show="totalCount">
      <el-pagination background layout="total, prev, pager, next" :page-size="limit" :total="totalCount" :currentPage="page" @size-change="handleSizeChange" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import moment from 'moment'; // eslint-disable-line
import Indicators from './components/indicators.vue';
import TenantMonitor from '@/services/tenant-monitor.service'; // eslint-disable-line

export default {
  components: { Indicators },
  data() {
    return {
      pageTo: '', // 租户监控以及资源任务管理判断
      resourceOverview: {
        cpu: 0,
        gpu: 0,
        memory: 0,
        task_count: 0,
        task_failed_count: 0,
        task_running_count: 0,
        task_success_count: 0,
        used_cpu: 0,
        used_gpu: 0,
        used_memory: 0,
        task_creating_count: 0,
        task_waiting_count: 0
      }, // 资源总览
      dataList: [],
      totalCount: 0,
      page: 1,
      limit: 10,
      emptyText: '暂无数据',
      searchForm: {
        task_type: '',
        task_status: '',
        username: '',
        time: []
      },
      pickerOptions: {
        shortcuts: [{
          text: '最近一天',
          onClick(picker) {
            const end = new Date();
            const start = new Date();
            start.setTime(start.getTime() - 3600 * 1000 * 24);
            picker.$emit('pick', [start, end]);
          }
        }, {
          text: '最近一周',
          onClick(picker) {
            const end = new Date();
            const start = new Date();
            start.setTime(start.getTime() - 3600 * 1000 * 24 * 7);
            picker.$emit('pick', [start, end]);
          }
        }, {
          text: '最近一个月',
          onClick(picker) {
            const end = new Date();
            const start = new Date();
            start.setTime(start.getTime() - 3600 * 1000 * 24 * 30);
            picker.$emit('pick', [start, end]);
          }
        }]
      },
      // 请求方式
      taskType: [
        { name: '训练任务', type: 'train' },
        { name: '算法工作台', type: 'workbench' },
        { name: '压缩任务', type: 'compress' },
        { name: '模型服务', type: 'service' },
        { name: '批量图像增强', type: 'imgEnhancement' },
        { name: '模型推理', type: 'predictServer' },
        { name: '模型镜像', type: 'image' },
        { name: '模型压缩工作台', type: 'compress_workbench' }
      ],
      taskStatusArr: [
        { name: '任务排队中', type: 'WAITING' },
        { name: '任务创建中', type: 'CREATING' },
        { name: '任务运行中', type: 'RUNNING' },
        { name: '任务终止', type: 'STOP' },
        { name: '排队取消', type: 'CANCEL' },
        { name: '任务完成', type: 'SUCCESS' },
        { name: '任务失败', type: 'FAILED' },
      ],
      setting: {
        expandTrigger: 'hover',
        value: 'id',
        label: 'short_name',
        children: 'spaces'
      },
      spaceName: []
    };
  },
  created() {
    // 当前页 租户监控以及资源任务管理判断
    this.pageTo = this.$route.name;
    this.spaceName = [this.tenant.id, this.space.id];
    if (this.spaceName.length) {
      this.changeSpace();
    }
  },
  computed: {
    ...get('space/*'),
    // 终止按钮是否显示
    stopShow() {
      return function (row) { // eslint-disable-line
        return row.task_status === 'RUNNING';
      };
    },
    // 取消是否显示
    waitingShow() {
      return function (row) { // eslint-disable-line
        return row.task_status === 'WAITING';
      };
    },
    spacesList() {
      return this.spaces;
    },
    resourceInfo() {
      return (info) => {
        let text = '';
        if (info && JSON.stringify(info) !== '{}') {
          const { cpu, gpu, memory } = info;
          text = `cpu: ${cpu / 1000}核，gpu: ${gpu}张，内存: ${memory / 1024}G`;
        }
        return text;
      };
    }
  },
  methods: {
    // 切换项目组or重新获取数据
    changeSpace() {
      this.getResourceTask();
      this.getDataList();
    },
    // 获取资源任务统计
    getResourceTask() {
      TenantMonitor.getResourceTask(this.spaceName[1]).then((res) => {
        this.resourceOverview = res.data;
      });
    },
    // 获取任务列表
    getDataList() {
      const {
        time, task_type, task_status, username
      } = this.searchForm;
      const data = {
        limit: this.limit,
        page: this.page,
        task_type,
        task_status,
        username,
      };
      if (time.length) {
        data.begin_time = parseInt(moment(time[0]).valueOf() / 1000); // eslint-disable-line
        data.end_time = parseInt(moment(time[1]).valueOf() / 1000); // eslint-disable-line
      }
      TenantMonitor.getResourceList(this.spaceName[1], data).then((res) => {
        this.dataList = res.data;
        this.totalCount = res.total_count;
      });
    },
    // 搜索
    searchData() {
      this.limit = 10;
      this.page = 1;
      this.getDataList();
    },
    // 重置
    resetForm() {
      this.limit = 10;
      this.page = 1;
      this.searchForm = {
        task_type: '',
        username: '',
        task_status: '',
        time: []
      };
      this.getDataList();
    },
    // 取消
    cancelTrain(row) {
      const params = {
        task_type: row.task_type,
        task_status: "CANCEL"
      };
      this.operateTask(row.task_id, params, '任务取消成功');
    },
    // 终止
    stopTrain(row) {
      const params = {
        task_type: row.task_type,
        task_status: "STOP"
      };
      this.operateTask(row.task_id, params, '任务终止成功');
    },
    operateTask(task_id, params, msg) {
      TenantMonitor.editResourceTask(this.spaceName[1], task_id, params).then(() => {
        this.$message({
          showClose: true,
          message: msg,
          type: 'success'
        });
        this.changeSpace();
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
    },
    // 跳转到各自详情
    gotoOrigin(row) {
      console.log(row);
      let jumpInfo = {};
      if (['workbench', 'compress', 'predictServer', 'imgEnhancement', 'compress_workbench'].includes(row.task_type)) {
        TenantMonitor.getJumpInfo(this.space.id, { task_id: row.task_id, task_type: row.task_type }).then((res) => {
          console.log(res);
          jumpInfo = res.data;
          const text = `是否确认前往${this.taskType.filter(item => item.type === row.task_type)[0].name}查看【${row.task_name}】详情`;
          this.$confirm(text, "跳转", {
            confirmButtonText: "确定",
            cancelButtonText: "取消",
            type: "warning",
            closeOnClickModal: false,
          }).then(() => {
              switch (row.task_type) {
                case 'workbench': // 算法工作台
                  this.$router.push({
                    name: 'AlgorithmDetail',
                    params: {
                      id: jumpInfo.project_id,
                      type: jumpInfo.project_type
                    },
                  });
                  break;
                case 'compress': // 压缩任务
                  this.$router.push({
                    name: 'CompressVersionDetail',
                    params: {
                      id: jumpInfo.compress_project_id,
                      compressType: jumpInfo.compress_type,
                      version: jumpInfo.compress_version_id
                    },
                  });
                  break;
                case 'predictServer': // 模型推理
                  this.$router.push({
                    name: 'VersionDetail',
                    params: {
                      repoId: jumpInfo.model_repo_id,
                      versionId: jumpInfo.model_version_id
                    }
                  });
                  break;
                case 'imgEnhancement': // 批量图像增强
                  this.$router.push({
                    name: 'WorkSpaceDetail',
                    params: {
                      id: jumpInfo.workspace_id,
                      breadLabel: jumpInfo.workspace_name
                    }
                  });
                  break;
                case 'compress_workbench':
                  this.$router.push({
                    name: 'ModelCompressionDetail',
                    params: {
                      id: jumpInfo.project_id,
                      breadLabel: jumpInfo.project_name
                    },
                  });
                  break;
                default:
              }
          }).catch(() => {
            this.$message({
              type: 'info',
              message: '已取消跳转'
            });
          });
        });
      } else {
        const text = `是否确认前往${this.taskType.filter(item => item.type === row.task_type)[0].name}查看【${row.task_name}】详情`;
        this.$confirm(text, "跳转", {
          confirmButtonText: "确定",
          cancelButtonText: "取消",
          type: "warning",
          closeOnClickModal: false,
        }).then(() => {
          switch (row.task_type) {
            case 'service': // 模型服务
              this.$router.push({
                name: 'ServingDetail',
                params: {
                  id: row.task_id,
                },
              });
              break;
            case 'train': // 训练任务
              this.$router.push({
                name: 'TrainDetail',
                params: {
                  id: row.task_id,
                },
              });
              break;
            case 'image': // 模型镜像
              this.$router.push({
                name: 'MirrorDetail',
                params: {
                  id: row.task_id,
                },
              });
              break;
            default:
          }
        }).catch(() => {
          this.$message({
            type: 'info',
            message: '已取消跳转'
          });
        });
      }
    }
  }
};
</script>
<style lang="scss" scoped>
@import './index.scss';
</style>
