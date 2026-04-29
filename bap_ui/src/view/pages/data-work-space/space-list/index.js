import { get } from 'vuex-pathify';
import Vue from 'vue';

// api
import WorkSpaceService from '@/services/work-space.service';
// dialogs
import CreateWorkSpace from '../../dialogs/create-work-space.vue';

export default {
  name: 'WorkSpace',
  data() {
    const columns = [{
      name: '工作区名称',
      key: 'name'
    }, {
      name: '数据个数',
      key: 'file_count'
    }, {
      name: '工作区状态',
      key: 'status',
      formatter: this.dataFormat
    }, {
      name: '原数据路径',
      key: 'source_path',
    }, {
      name: '创建时间',
      key: 'created_at',
      sortable: true,
      formatter: this.updateDateFormat
    }];
    return {
      datasets: [],
      creDatShow: false,
      editType: 'create',
      currentDataset: {},
      spaceId: '',
      datasetCount: 0,
      curPage: 1,
      pageSize: 10,
      emptyText: '暂无数据',
      datasetName: '',
      columns,
      search: '',
      timer: null
    };
  },

  components: {
    CreateWorkSpace,
  },

  created() {
    this.init();
  },

  computed: {
    ...get('space/*'),
  },
  beforeDestroy() {
    if (this.timer) {
      clearInterval(this.timer);
    }
  },
  destroyed() {
    if (this.timer) {
      clearInterval(this.timer);
      this.timer = null;
    }
  },
  methods: {
    init() {
      this.$_unitDate = Vue.filter('unix_date');
      this.getSpaceId();
      this.listDataSpace();
      this.timer = setInterval(() => {
        this.listDataSpace();
      }, 3000);
    },
    openCreDataset() {
      this.editType = 'create';
      this.creDatShow = true;
      this.datasetName = this.$route.params.breadLabel;
    },
    closeCreDataset() {
      this.creDatShow = false;
      this.currentDataset = {};
    },
    openEditDataset(dataset) {
      this.$router.push({
        name: 'WorkSpaceDetail',
        params: {
          id: dataset.id,
          breadLabel: dataset.name
        }
      });
    },

    // 获取工作区列表
    listDataSpace() {
      const data = {
        space_id: this.spaceId,
        limit: this.pageSize,
        page: this.curPage,
        name: this.search,
        search_mode: 'like',
      };
      WorkSpaceService.list(data).then((res) => {
        this.datasets = res.data;
        this.datasetCount = res.total_count;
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
      this.listDataSpace();
    },
    getSpaceId() {
      this.spaceId = this.space.id;
    },

    createDataset(dataset) {
      this.creDatShow = false;
      WorkSpaceService.create(this.spaceId, dataset).then(() => {
        this.$message({
          showClose: true,
          message: '工作区创建成功！',
          type: 'success'
        });
        this.listDataSpace();
      });
    },
    // 删除工作区
    deleteConfirm(row) {
      this.deleteDataspace(row);
    },
    deleteDataspace({ id, name }) {
      this.$confirm(`是否确定删除工作区${name}？`, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
        // center: true,
      }).then(() => {
        WorkSpaceService.delete(this.spaceId, id).then(() => {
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

    // 转换时间戳
    updateDateFormat(row) {
      return this.$_unitDate(row.updated_at);
    },
    // 转换类型
    dataFormat({ status }) {
      const type = {
        success: '正常',
        creating: '创建中'
      };
      const h = this.$createElement;
      const dom = h('span', { class: `status ${status}` }, type[status]);
      return dom;
    },
    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      this.listDataSpace();
    },
  },
};
