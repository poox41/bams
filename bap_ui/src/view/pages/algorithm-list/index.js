import { get } from 'vuex-pathify';
import Vue from 'vue';
import Base64 from 'base-64';
import tools from '@/tools';
// dialogs
import CreateAlgorithm from '../dialogs/create-algorithm.vue';
// api
import AlgorithmService from '@/services/algorithm-new.service';
import WorkSpaceService from '@/services/work-space.service';

export default {
  name: 'AlgorithmList',
  data() {
    return {
      list: [],
      dataCount: 0,
      editType: false,
      curUserItem: {},
      curPage: 1,
      pageSize: 10,
      project_type: '',
      emptyText: '暂无数据',
      search: '',
      componentAdress: [],
      projectType: [
        { label: '所有类型', value: '' },
        { label: '任务式开发', value: 'task' },
        { label: 'NoteBook', value: 'notebook' },
        { label: '可视化开发', value: 'visualization' },
      ]
    };
  },

  computed: {
    ...get('space/*'),
    ...get('auth/*'),
  },

  components: {
    CreateAlgorithm,
  },

  created() {
    this.init();
    this.getComponentAdress();
  },

  methods: {
    init() {
      this.$_unitDate = Vue.filter('unix_date');
      this.getUsernameList();
    },
    // 获取用户列表
    getUsernameList() {
      const data = {
        limit: this.pageSize,
        page: this.curPage,
        name: this.search,
        space_id: this.space.id,
        project_type: this.project_type
      };
      AlgorithmService.list(data).then((res) => {
          this.list = res.data;
          this.dataCount = res.total_count;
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
      this.getUsernameList();
    },
    deleteConfirm(row) {
      const text = '是否确认删除算法项目？';
      this.$confirm(text, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
        // center: true,
      }).then(() => {
        this.delete(row.id);
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },
    async delete(id) {
      await AlgorithmService.delete(this.space.id, id);
      this.$message({
        showClose: true,
        type: 'success',
        message: '删除成功'
      });
      this.searchData();
    },
    // 打开新建用户弹层
    openDialog() {
      this.editType = false;
      this.$refs.algorithmDialog.show();
    },
    // 关闭弹层
    closeDialog() {
      this.curUserItem = {};
      this.curSpaceItem = {};
      this.editType = false;
    },
    create(data) {
      AlgorithmService.create(this.space.id, data).then((res) => {
        if (res) {
          this.$message({
            showClose: true,
            message: '创建成功！',
            type: 'success'
          });
          this.searchData();
        }
      });
    },
    // 获取组件平台地址
    getComponentAdress() {
      WorkSpaceService.getComponentAdress().then((res) => {
        this.componentAdress = res.data;
      });
    },
    // 跳转算法详情页
    goDetailPage(item) {
      if (item.project_type === 'visualization') {
        const iv = tools.utils.randomWord(false, 16);
        const password = tools.utils.randomEncrypt(this.userInfo.username, iv);
        const passEncrypt = JSON.stringify({
          password,
          iv,
        });
        const username = Base64.encode(passEncrypt);
        // 是否具有算法管理权限
        const isCanManage = tools.utils.getBtnPermission('AlgorithmList', 'workbench.manage');
        const localNetPath = tools.utils.getLocalNetPath();
        const origin = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin; // eslint-disable-line
        if (window.location.hostname === 'localhost') {
          console.log(`http://localhost:8599/?username=${username}&algorithmId=${item.id}&spaceId=${this.space.id}&platForm=t_visual&origin=${origin}&isCanManage=${isCanManage}`);
          window.open(`http://localhost:8599/?username=${username}&algorithmId=${item.id}&spaceId=${this.space.id}&platForm=t_visual&origin=${origin}&isCanManage=${isCanManage}`);
        } else {
          window.open(`http://${this.componentAdress[0].service_host}/?username=${username}&algorithmId=${item.id}&spaceId=${this.space.id}&platForm=t_visual&origin=${origin}&isCanManage=${isCanManage}`);
        }
      } else {
        this.$router.push({
          name: 'AlgorithmDetail',
          params: {
            id: item.id,
            type: item.project_type
          },
        });
      }

    },
    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      this.getUsernameList();
    },
    // 转换时间戳
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    }
  },
};
