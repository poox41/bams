<!--
 * @Description: 工作区
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-10 09:41:09
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-10 13:58:36
-->
<template>
  <div class="work-space-detail">
    <!-- header -->
    <div class="space-detail-header">
      <div class="detail-header-name" @click="createArea(true)">
        <p class="header-name">{{workspaceDetail.name}}</p>
        <p class="detail-show">
          <span>数据目录：</span><span>{{workspaceDetail.source_path}} &nbsp;&nbsp;&nbsp;&nbsp;</span>
          <span>数据个数：</span><span>{{workspaceDetail.file_count}}</span>
          </p>
      </div>
      <div class="detail-header-oper" v-if="pageFrom === 'DataWorkSpaceList'">
        <el-button size="small" @click="deleteWorkspace" v-permission:DataWorkSpaceList="'workspace.manage'">删除工作区</el-button>
        <el-button type="primary" size="small" v-permission:DataWorkSpaceList="'annotation.manage'" @click="createArea(false)">创建标注任务&nbsp;&nbsp;<i :class="isShowCreateBtn ? 'el-icon-arrow-up' : 'el-icon-arrow-down'"></i></el-button>
        <div class="create-btn" v-if="isShowCreateBtn">
          <p @click="operateTask('alone')">创建标注任务</p>
          <p @click="operateTask('collaboration')">创建协作标注任务</p>
        </div>
      </div>
    </div>
    <!-- content -->
    <div class="space-detail-content" @click="createArea(true)">
      <!-- 左侧任务列表区 -->
      <TaskList ref="tasklist" v-loading="taskListLoading" :activeItem ="activeCollapseItem" :annotationList="annotationList" @toCheckTask="checkTask" @toCheckTAdmin="checkAdmin" @tagsSelect="changeTagsSelected"/>
      <!-- 右侧详情区 -->
      <div class="content-list-container">
        <div class="content-task-operate" v-if="isShowTaskOperate">
          <p class="task-name">{{annotationName}}</p>
          <!-- 1.权限树：管理权限者拥有此权限 2.工作台时不展示。另外此项与协作者无关，因协作者本身不可操作-->
          <div class="operate-btn" v-if="isWorkspace" v-permission:DataWorkSpaceList="'annotation.manage'">
            <p class="btn-style" @click="publishDataset"><i class="newiconfont icon-fabu oper-icon"></i><span>发布数据集</span></p>
            <p class="btn-style" v-if="annotationType !== 'text_detect'" @click="importTagsGroup"><i class="newiconfont icon-daoru oper-icon"></i><span>导入标签组</span></p>
            <p class="btn-style" @click="workSpaceSync"><i class="newiconfont icon-tongbugongzuotai oper-icon"></i><span>同步工作台</span></p>
            <p class="btn-style" @click="deleteAnnotationTask"><i class="newiconfont icon-Delete oper-icon"></i><span>删除</span></p>
          </div>
        </div>
        <div class="content-btn-list">
          <!-- 权限树：拥有查看权限即可 -->
          <div class="list-container" v-loading="toolsLoading">
            <el-button v-for="bthItem in toolsList" @click="chooseTool(bthItem.tool_id)" :key="bthItem.tool_id" size="small" :type="selectedPlatform === bthItem.tool_id ? 'primary' : ''">{{bthItem.tool_name}}</el-button>
            <el-button v-permission:DataWorkSpaceList="'annotation.manage'" v-if="annotationId === 'workspace'" @click="chooseTool('batchDelete')" key="batchDelete" size="small" :type="selectedPlatform === 'batchDelete' ? 'primary' : ''">{{isBatchDelete ? '取消批量删除' : '批量删除'}}</el-button>
          </div>
          <div class="btn-search">
            <el-input maxlength="45" v-model="file_name" @change="querySearch(true)" clearable prefix-icon="el-icon-search" placeholder="搜索名称" class="search" size="small" />
            <el-button class="refresh-btn" size="small" icon="el-icon-refresh" @click="querySearch(false)"></el-button>
          </div>
        </div>
        <!-- 图片列表 -->
        <div :class="isShowTaskOperate ? 'content-pic-container-operate' : 'content-pic-container'" v-loading="annotationImageLoading">
          <div class="list-content-pic-container">
            <!-- :class="{ shake: selectedPlatform === 'batchDelete' }"  -->
            <el-checkbox-group v-model="checkList"  class="list-content-pic" v-if="annotationImageList.length">
              <div class="content-pic-item"  v-for="(item, index) in annotationImageList" :key="index">
                <!-- <img :src="imageLoading" /> -->
                <el-checkbox v-if="selectedPlatform === 'batchDelete' && isBatchDelete" class="pic-check" :label="item.file_paths.filename" :key="item.file_paths.filename"></el-checkbox>
                <img  @click="toImageOperate(item)" :src="item.file_paths && item.file_paths.thumbnail_url ? urlImage(item.file_paths.thumbnail_url) : imageLoading" />
                <el-tooltip  @click="toImageOperate(item)" class="item" effect="dark" :content="item.file_paths && item.file_paths.filename" placement="top">
                  <p class="pic-name">{{item.file_paths && item.file_paths.filename}}</p>
                </el-tooltip>
                <el-tooltip  @click="toImageOperate(item)" class="item" effect="dark" v-show="item.tags" :content="item.tags" placement="top">
                  <p class="mark-list">{{item.tags}}</p>
                </el-tooltip>
              </div>
            </el-checkbox-group>
            <Empty text="暂无数据" textMemo="" v-else/>
          </div>
        </div>
        <!-- 分页器 -->
        <div class="list-content-pagination">
          <div>
            <el-button v-if="annotationId === 'workspace' && selectedPlatform === 'batchDelete'" @click="checkAll" key="pageAll" size="mini" >{{recordPageCheck[this.page] && recordPageCheck[this.page].isCheck ? '取消本页全选' :'本页全选'}}</el-button>
            <el-button v-if="annotationId === 'workspace' && selectedPlatform === 'batchDelete'" @click="batchDeleteImage" key="confirm" size="mini" type="primary">确定</el-button>
          </div>
          <el-pagination background layout="total, prev, pager, next, sizes, jumper" :page-sizes="pageSizes" :page-size="limit" :total="total" :currentPage="page" @size-change="handleSizeChange" @current-change="handleCurrentChange"></el-pagination>
        </div>
      </div>
    </div>
    <!-- 创建标注任务 -->
    <CreateTask v-if="createTaskVisible" :taskType="taskType" :workspaceId="workspaceId" @closeDialog="operateTask"></CreateTask>
    <!-- 发布数据集 -->
    <PublishDataset ref="publishDataset" :annotationDetail="annotationDetail" :annotationId="annotationId"/>
    <!-- 导入标签组 -->
    <ImportTagGroup ref="importTag" :annotationId="annotationId" @closeDialog="refreshAnnotation"/>
  </div>
</template>
<script>
import WorkSpaceService from '@/services/work-space.service'; // eslint-disable-line
import Base64 from 'base-64';
import tools from '@/tools'; // eslint-disable-line
import { get } from 'vuex-pathify';
import CreateTask from './components/create-task.vue';
import PublishDataset from './components/publish-dataset.vue';
import ImportTagGroup from './components/import-tag-group.vue';
import TaskList from './components/task-list.vue';
import Empty from '@/view/components/empty.vue';

export default {
  components: {
    CreateTask, PublishDataset, ImportTagGroup, TaskList, Empty
  },
  beforeRouteEnter(to, from, next) {
    next((vm) => {
      if (from.name) {
        window.localStorage.setItem('FROM', from.name);
      }
      vm.judgePageFrom();
    });
  },
  data() {
    return {
      pageFrom: 'DataWorkSpaceList', // 从数据工作区DataWorkSpaceList跳转or协作标注任务TeamAnnotationTaskList跳转而来
      workspaceId: '', // 工作区id
      workspaceDetail: {}, // 工作区详情
      isShowCreateBtn: false, // 创建标注任务下拉域
      isShowTaskOperate: false, // 标注任务显示操作按钮
      selectedPlatform: '', // 选定的处理组件
      taskType: '', // 创建标注任务类型，协作or单人
      createTaskVisible: false, // 标注任务弹框
      annotationList: [], // 标注任务工作台列表
      annotationDetail: {}, // 标注任务展开详情
      annotationImageLoading: false, // 图片列表区loading
      annotationImageList: [], // 标注任务图片详情
      toolsList: [], // 工具栏按钮
      annotationType: 'workspace', // 标注类型，工作台为workspace
      annotationName: '', // 当前查看的标注任务名称
      annotationId: 'workspace', // 当前查看的标注任务id
      isWorkspace: false, // 是否为工作台
      taskListLoading: false, // 左侧loading
      toolsLoading: false, // 按钮loading
      activeCollapseItem: '', // 左侧激活的手风琴页
      componentAdress: '', // 组件平台地址
      // 标注任务分页
      page: 1,
      limit: 15,
      total: 0,
      tags: '', // 标签
      file_name: '', // 文件名
      pageSizes: [15, 30, 40, 50, 100], // 分页组
      imageLoading: require('../../../../assets/img/imageLoading.gif'), // eslint-disable-line
      checkList: [], // 需删除的图片列表
      recordPageCheck: {}, // 记录是否全选
      isBatchDelete: false // 批量删除按钮显示
    };
  },
  computed: {
    ...get('auth/*'),
    ...get('space/*'),
    urlImage() {
      // eslint-disable-next-line
      return function (val) {
        if (window.location.hostname === 'localhost') {
          const api = process.env.VUE_APP_API_ANNOTATION;
          return `${api}${val}`;
        }
        const localNetPath = tools.utils.getLocalNetPath();
        const origin = window.__POWERED_BY_QIANKUN__ ? `${localNetPath}${val}` : `${window.location.origin}${val}`; // eslint-disable-line
        return origin;
      };
    }
  },
  created() {
    this.dynamicsizes();
    // 获取组件平台地址
    this.getComponentAdress();
  },
  methods: {
    // 根据分辨率获取缩略图首屏数据
    dynamicsizes() {
      // 分辨率界限
      const screenBound = [768, 850, 1050, 1180, 1500, 1800, 1920, 999999];
      const index = screenBound.findIndex(item => item > document.body.clientWidth); // window.screen.width
      let pageSizes = [];
      let limit = 0;
      switch (index) {
        case 0:
        case 1:
          pageSizes = [10, 30, 40, 50, 100];
          limit = 10;
          break;
        // 3
        case 2:
          pageSizes = [15, 30, 40, 50, 100];
          limit = 15;
          break;
        // 4 or 5
        case 3:
        case 4:
          pageSizes = [20, 30, 40, 50, 100];
          limit = 20;
          break;
        // 6
        case 5:
          pageSizes = [24, 40, 50, 70, 100];
          limit = 24;
          break;
        // 7
        case 6:
          pageSizes = [28, 70, 105, 140, 175];
          limit = 28;
          break;
        // 8
        case 7:
          pageSizes = [32, 80, 120, 160, 200];
          limit = 32;
          break;
        default:
          pageSizes = [15, 30, 40, 50, 100];
          limit = 15;
      }
      this.pageSizes = pageSizes;
      this.limit = limit;
    },
    // 页面来源
    judgePageFrom() {
      this.pageFrom = window.localStorage.getItem('FROM');
      this.workspaceId = this.$route.params.id;
      // 工作区详情
      this.getWorkspaceDetail();
      // 标注列表
      this.getAnnotationList();
      if (this.pageFrom === 'DataWorkSpaceList') {
        // 图片列表
        this.annotationImageLoading = true;
        this.annotationId === 'workspace' ? this.getWorkspaceImageList() : null;
        // 获取工具栏
        this.getWorkspaceTools('workspace');
      } else {
        this.annotationId = this.$route.params.annotationId;
        // 激活的手风琴页
        this.activeCollapseItem = `collaboration${this.$route.params.annotationId}`;
      }
    },
    // 获取组件平台地址
    getComponentAdress() {
      WorkSpaceService.getComponentAdress().then((res) => {
        this.componentAdress = res.data;
      });
    },
    // 获取工作区详情
    getWorkspaceDetail() {
      WorkSpaceService.getWorkspaceDetail(this.space.id, this.workspaceId).then((res) => {
        this.workspaceDetail = res.data;
      });
    },
    // 获取所有标注任务列表
    getAnnotationList() {
      this.annotationList = [];
      this.taskListLoading = true;
      // 部分数据初始化
      this.$refs.tasklist.saveId = '';
      this.$refs.annotationDetail = {};
      WorkSpaceService.getAnnotationlist(this.space.id, this.workspaceId).then((res) => {
        let resData = [];
        if (this.pageFrom !== 'DataWorkSpaceList') {
          // 来自协作任务，直接显示当前该任务
          resData = res.data.filter(item => item.id === this.annotationId);
          resData[0].active = true;
          this.$refs.tasklist.checkTask(resData[0].id, resData[0].name, `collaboration${resData[0].id}`);
        } else {
          // 来自数据工作区
          resData = res.data;
          resData.map(annotationItem => annotationItem.active = false); // eslint-disable-line
          const annotationExit = resData.filter(item => item.id === this.annotationId);
          // 来自数据工作区才展示工作台
          if (annotationExit.length) {
            // 重新请求列表时，再次展开上次点击的
            annotationExit[0].active = true;
            resData.unshift({
              task_type: "workspace",
              name: "工作台",
              id: "workspace",
              active: false
            });
            // 激活的手风琴页
            this.activeCollapseItem = `${annotationExit[0].task_type}${annotationExit[0].id}`;
            this.$refs.tasklist.checkTask(annotationExit[0].id, annotationExit[0].name, `${annotationExit[0].task_type}${annotationExit[0].id}`);
          } else {
            resData.unshift({
              task_type: "workspace",
              name: "工作台",
              id: "workspace",
              active: true
            });
          }
        }
        this.annotationList = JSON.parse(JSON.stringify(resData));
      }).finally(() => {
        this.taskListLoading = false;
      });
    },
    // 名称搜索 isResetPage是否重置页码
    querySearch(isResetPage = true) {
      if (isResetPage) {
        this.page = 1;
      } else {
        // 点击的刷新按钮，此时获取下-标注任务详情
        this.annotationId !== 'workspace' && this.$refs.tasklist.getDetail(this.annotationId);
      }
      this.annotationId !== 'workspace' ? this.getAnnotationImageList() : this.getWorkspaceImageList();
    },
    // 修改tags选择
    changeTagsSelected(tags) {
      this.page = 1;
      this.tags = tags;
      this.annotationId !== 'workspace' ? this.getAnnotationImageList() : this.getWorkspaceImageList();
    },
    // 获取标注图片列表
    getAnnotationImageList() {
      const {workspaceId: data_workspace_id, page, limit, tags, file_name} = this // eslint-disable-line
      const params = {
        data_workspace_id,
        page,
        limit,
        tags,
        file_name,
        search_mode: 'like',
      };
      this.annotationImageLoading = true;
      WorkSpaceService.getAnnotationImageList(this.space.id, this.annotationId, params).then((res) => {
        this.annotationImageList = res.data;
        this.total = res.total_count;
        this.annotationImageLoading = false;
      });
    },
    // 获取工作台图片列表
    getWorkspaceImageList() {
      const {workspaceId, page, limit, file_name} = this // eslint-disable-line
      let file_type = '';
      if (this.selectedPlatform === 't_video_draw_frame') {
        file_type = 'video';
      } else if (this.selectedPlatform === 't_img_enhancement' || this.selectedPlatform === 't_batch_img_enhancement') {
        file_type = 'image';
      }
      const params = {
        page,
        limit,
        file_name,
        search_mode: 'like',
        file_type
      };
      this.annotationImageLoading = true;
      WorkSpaceService.getWorkspaceImageList(this.space.id, workspaceId, params).then((res) => {
        this.annotationImageList = res.data;
        this.total = res.total_count;
        this.annotationImageLoading = false;
        // 用来记录删除时，*页是否全选
        if (JSON.stringify(this.recordPageCheck) === '{}') {
          for (let i = 1; i <= res.total_page; i++) { // eslint-disable-line
            this.recordPageCheck[i] = {
              isCheck: false
            };
          }
        }
      });
    },
    // 创建标注任务显示区域
    createArea(flag = false) {
      this.isShowCreateBtn = flag ? false : !this.isShowCreateBtn;
    },
    // 新建or关闭 标注/协作标注任务 flag: 弹框显示, isRefresh:是否重新刷新标注列表
    operateTask(type, flag = true, isRefresh = false) {
      if (type) {
        this.taskType = type;
        this.createArea(false);
      }
      // 弹框
      this.createTaskVisible = flag;
      if (isRefresh) {
        // 刷新列表
        this.getAnnotationList();
      }
    },
    // 是否为当前标注任务的管理员
    checkAdmin(annotation_type, annotationDetail) {
      this.isWorkspace = true; // 当前为查看协作人任务，而非工作台
      // 初始化
      this.selectedPlatform = '';
      this.annotationType = annotation_type;
      // 获取工具栏
      this.toolsList = [];
      this.getWorkspaceTools(annotation_type);
      // 当前标注任务详情
      this.annotationDetail = annotationDetail;
    },
    // 查看标注任务
    checkTask(id, name) {
      this.page = 1;
      this.isBatchDelete = false;
      // 删除初始化使用
      this.checkList = [];
      this.recordPageCheck = {};
      // 标注任务名称
      this.annotationName = name;
      this.annotationId = id;
      // 初始化tag
      this.tags = '';
      // 是否显示标注任务操作列表
      this.isShowTaskOperate = id !== 'workspace';
      // 获取图片列表
      this.annotationImageList = [];
      id !== 'workspace' ? this.getAnnotationImageList() : this.getWorkspaceImageList();
    },
    // 获取工作区工具栏
    getWorkspaceTools(annotation_type) {
      this.toolsLoading = true;
      WorkSpaceService.getWorkspaceTools(this.space.id, this.workspaceId, annotation_type).then((res) => {
        this.toolsList = res.data;
      }).finally(() => {
        this.toolsLoading = false;
      });
    },
    // 选择工具
    chooseTool(id) {
      this.selectedPlatform = id;
      this.annotationId === 'workspace' && this.getWorkspaceImageList();
      if (id === 'batchDelete') {
        this.isBatchDelete = !this.isBatchDelete;
        if (!this.isBatchDelete) {
          this.checkList = [];
        }
      } else {
        this.isBatchDelete = false;
      }
    },
    // 本页全选
    checkAll() {
      this.recordPageCheck[this.page].isCheck = !this.recordPageCheck[this.page].isCheck;
      if (this.recordPageCheck[this.page].isCheck) {
        // 全选
        this.annotationImageList.forEach((element) => {
          if (!this.checkList.includes(element.file_paths.filename)) {
            this.checkList.push(element.file_paths.filename);
          }
        });
      } else {
        // 取消全选
        this.annotationImageList.forEach((element) => {
          if (this.checkList.includes(element.file_paths.filename)) {
            this.checkList.splice(this.checkList.indexOf(element.file_paths.filename), 1);
          }
        });
      }
    },
    // 批量删除操作
    batchDeleteImage() {
      if (!this.checkList.length) {
        this.$message({
          showClose: true,
          message: '请先选择需要删除的文件！',
          type: 'error'
        });
        return;
      }
      this.$confirm(`是否确定删除文件？`, `批量删除`, {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
      }).then(() => {
        const params = {
          file_list: this.checkList
        };
        WorkSpaceService.deleteWorkspaceImage(this.space.id, this.workspaceId, params).then(() => {
          this.$message({
            showClose: true,
            message: '批量删除成功！',
            type: 'success'
          });
          this.recordPageCheck = {};
          this.page = 1;
          this.getWorkspaceDetail(); // 同步个数
          this.getWorkspaceImageList();
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // 删除工作区
    deleteWorkspace() {
      this.$confirm(`是否确定删除工作区${this.workspaceDetail.name}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        closeOnClickModal: false,
        type: 'warning',
      }).then(() => {
        WorkSpaceService.delete(this.space.id, this.workspaceId).then(() => {
          this.$message({
            showClose: true,
            message: '删除成功！',
            type: 'success'
          });
          this.$router.push({
            name: 'DataWorkSpaceList',
          });
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // 发布数据集
    publishDataset() {
      this.$refs.publishDataset.show();
    },
    // 导入标签组
    importTagsGroup() {
      this.$refs.importTag.show();
    },
    // 关闭导入标签组 导入成功则刷新标注列表
    refreshAnnotation() {
      // 重新获取标注列表
      this.getAnnotationList();
    },
    // 同步工作台
    workSpaceSync() {
      this.$confirm(`此操作会从工作台中同步差异文件到任务中，如果为协作任务则会将对应标注对象平均分配到每位协作者。`, "是否确定同步工作台？", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        customClass: 'messageBox-custom',
        closeOnClickModal: false,
        type: 'warning',
      }).then(() => {
        const params = {
          data_workspace_id: this.workspaceId
        };
        WorkSpaceService.syncWorkspace(this.space.id, this.annotationId, params).then(() => {
          this.$message({
            showClose: true,
            message: '工作台同步成功！',
            type: 'success'
          });
          this.getAnnotationImageList();
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消同步工作台'
        });
      });
    },
    // 删除标注任务
    deleteAnnotationTask() {
      this.$confirm(`是否确定删除标注任务${this.annotationName}?`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        closeOnClickModal: false,
        type: 'warning',
      }).then(() => {
        WorkSpaceService.deleteAnnotationTask(this.space.id, this.annotationId).then(() => {
          this.$message({
            showClose: true,
            message: '标注任务删除成功！',
            type: 'success'
          });
          // 来源数据工作区 删除后回到工作台
          if (this.pageFrom === 'DataWorkSpaceList') {
            // 获取标注任务列表
            this.getAnnotationList();
            // 重置为工作台
            this.resetToWorkspace();
          } else {
            // 来源协作标注任务
            this.$router.push({
              name: 'TeamAnnotationTaskList',
            });
          }
        });
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    // 重置为工作台
    resetToWorkspace() {
      // 更新工具栏
      this.getWorkspaceTools('workspace');
      this.isWorkspace = false;
      this.isShowTaskOperate = false;
      this.annotationId = 'workspace';
      this.annotationName = '工作台';
      this.annotationType = 'workspace';
      // 获取工作台列表
      this.getWorkspaceImageList();
    },
    // pagesize修改
    handleSizeChange(pageSize) {
      this.limit = pageSize;
      this.handleCurrentChange(this.page);
    },
    // 分页跳转
    handleCurrentChange(page) {
      this.page = page;
      this.annotationId !== 'workspace' ? this.getAnnotationImageList() : this.getWorkspaceImageList();
    },
    // 跳转组件平台
    toImageOperate(imageDetail) {
      // 批量删除操作
      if (this.selectedPlatform === 'batchDelete') {
        if (this.checkList.includes(imageDetail.file_paths.filename)) {
          this.checkList.splice(this.checkList.indexOf(imageDetail.file_paths.filename), 1);
        } else {
          this.checkList.push(imageDetail.file_paths.filename);
        }
        return;
      }
      if (this.selectedPlatform === '') {
        this.$message({
          showClose: true,
          message: '请先选择需要进行的操作',
          type: 'warning'
        });
        return;
      }
      const iv = tools.utils.randomWord(false, 16);
      const password = tools.utils.randomEncrypt(this.userInfo.username, iv);
      const passEncrypt = JSON.stringify({
        password,
        iv,
      });
      const username = Base64.encode(passEncrypt);
      // 当前图片id name
      let file = '';
      if (this.annotationType === 'workspace') {
        file = JSON.stringify({
          name: imageDetail.file_paths.filename
        });
      } else {
        file = JSON.stringify({
          id: imageDetail.id,
          name: imageDetail.name
        });
      }
      // 是否具有标注任务管理权限
      const isCanManage = tools.utils.getBtnPermission('DataWorkSpaceList', 'annotation.manage');
      const localNetPath = tools.utils.getLocalNetPath();
      const origin = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin; // eslint-disable-line
      // console.log(`http://${this.componentAdress[0].service_host}/?username=${username}&file=${file}&annotationId=${this.annotationId}&spaceId=${this.space.id}&type=${this.annotationType}&workspaceId=${this.workspaceId}&platForm=${this.selectedPlatform}&origin=${window.location.origin}&isCanManage=${isCanManage}`);
      if (window.location.hostname === 'localhost') {
        window.open(`http://localhost:8599/?username=${username}&file=${file}&annotationId=${this.annotationId}&spaceId=${this.space.id}&type=${this.annotationType}&workspaceId=${this.workspaceId}&platForm=${this.selectedPlatform}&origin=${origin}&isCanManage=${isCanManage}`);
      } else {
        window.open(`http://${this.componentAdress[0].service_host}/?username=${username}&file=${file}&annotationId=${this.annotationId}&spaceId=${this.space.id}&type=${this.annotationType}&workspaceId=${this.workspaceId}&platForm=${this.selectedPlatform}&origin=${origin}&isCanManage=${isCanManage}`);
      }
    }
  }
};
</script>
<style lang="scss" scoped>
@import './index.scss';
</style>
