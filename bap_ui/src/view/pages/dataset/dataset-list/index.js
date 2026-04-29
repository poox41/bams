import { get } from 'vuex-pathify';
import Vue from 'vue';

// api
import DatasetService from '@/services/dataset.service';
// dialogs
import CreateDataset from '../../dialogs/create-dataset.vue';
import Empty from '@/view/components/empty.vue';

export default {
  name: 'DatasetList',
  data() {
  const columns = [{
    name: '最近版本',
    key: 'version'
  }, {
    name: '数据个数',
    key: 'data_number'
  }, {
    name: '数据类型',
    key: 'data_type',
    formatter: this.dataFormat
  }, {
    name: '标注类型',
    key: 'annotation_type',
    formatter: this.annotationFormat
  }, {
    name: '备注',
    key: 'description'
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
      search: ''
    };
  },

  components: {
    CreateDataset,
    Empty,
  },

  created() {
    this.init();
  },

  computed: {
    ...get('space/*'),
  },

  methods: {
    goAll(breadLabel) {
      this.$router.push({
        name: 'AllDatasetList',
        params: {
          breadLabel,
        },
      });
    },
    init() {
      this.$_unitDate = Vue.filter('unix_date');
      this.$_unitType = Vue.filter('dataset_type');
      this.$_dataType = Vue.filter('data_type_filter');
      this.getSpaceId();
      this.listDatasets();
    },

    // dialogs control
    addVersion(name) {
      this.editType = 'createV';
      this.creDatShow = true;
      this.datasetName = name;
    },
    openCreDataset() {
      this.editType = 'create';
      this.creDatShow = true;
      this.datasetName = '';
    },
    closeCreDataset() {
      this.creDatShow = false;
      this.currentDataset = {};
    },
    openEditDataset(dataset, data) {
      this.$router.push({
        name: 'DatasetDetail',
        params: {
          id: dataset.id,
          last: data.length === 1
        }
      });
    },

    // 获取数据集列表
    listDatasets() {
      const data = {
        spaceId: this.spaceId,
        limit: this.pageSize,
        page: this.curPage,
        name: this.search
      };
      DatasetService.list(data).then((res) => {
        // const test = [{ name: '1111', data: [{ updated_at: '1111', aaa: 2222 }, { updated_at: '3333', aaa: 4444 }] }, { name: '1111', data: [{ updated_at: '1111', aaa: 2222 }, { updated_at: '3333', aaa: 4444 }] }, { name: '1111', data: [{ updated_at: '1111', aaa: 2222 }, { updated_at: '3333', aaa: 4444 }] }];
        this.datasets = res.data;
        this.datasetCount = res.total_count;
        // this.handleCurrentChange(1);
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
      this.listDatasets();
    },
    getSpaceId() {
      this.spaceId = this.space.id;
    },

    createDataset({ dataset, message }) {
      this.creDatShow = false;
      DatasetService.create(this.spaceId, dataset).then(() => {
        this.$message({
          showClose: true,
          message,
          type: 'success'
        });
        this.listDatasets();
      });
    },

    editDataset(dataset, datasetId) {
      this.creDatShow = false;
      DatasetService.update(this.spaceId, datasetId, dataset).then(() => {
        this.$message({
          showClose: true,
          message: '数据集信息修改成功！',
          type: 'success'
        });
        this.listDatasets();
      });
    },
    // 删除数据集
    deleteConfirm(name) {
      const text = `您确定删除数据集 [${name}] 吗？`;
      this.deleteDataset(name, 'delete', text);
    },
    deleteVersion(row, data) {
      const versionText = data.length > 1 ? `您确定删除数据集版本 [${row.version}] 吗？` : '删除数据集中最后一个版本会将该数据集一起删除，您确定删除吗？';
      this.deleteDataset(row.id, 'deleteVersion', versionText);
    },
    deleteDataset(name, url, text) {
      this.$confirm(text, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
        // center: true,
      }).then(() => {
        DatasetService[url](this.spaceId, name).then(() => {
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
    createDateFormat(row) {
      return this.$_unitDate(row.created_at);
    },

    // 转换时间戳
    updateDateFormat(row) {
      return this.$_unitDate(row.updated_at);
    },

    // 转换类型
    annotationFormat(row) {
      return this.$_unitType(row.annotation_type);
    },
    // 转换类型
    dataFormat(row) {
      return this.$_dataType(row.data_type);
    },
    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      this.listDatasets();
    },
  },
};
