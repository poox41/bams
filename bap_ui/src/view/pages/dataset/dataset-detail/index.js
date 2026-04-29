/*
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-31 14:21:46
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-10 13:59:37
 */
import { get } from 'vuex-pathify';
import FileImage from '../components/fileImage.vue';
import tools from '@/tools';
// api
import DatasetService from '@/services/dataset.service';

export default {
  name: 'DatasetDetail',
  data() {
    const form = {
 name: '数据集名称', version: '版本', label_format: '标注格式', data_number: '文件个数', data_type: '数据类型', annotation_type: '标注类型', description: '备注'
};
    return {
      info: {},
      form,
    };
  },
  components: {
    FileImage
  },
  created() {
    this.init();

  },

  computed: {
    ...get('space/*'),
    baseUrl() {
      if (window.location.hostname === 'localhost') {
        return process.env.VUE_APP_API_URL;
      }
      const localNetPath = tools.utils.getLocalNetPath();
      const origin = window.__POWERED_BY_QIANKUN__ ? localNetPath : window.location.origin; // eslint-disable-line
      return origin;
    },
  },

  methods: {
    goAll(breadLabel) {
      this.$router.push({
        name: 'AllDatasetList',
        params: {
          breadLabel,
          id: breadLabel
        },
      });
    },
    init() {
      this.detailDatasets();
    },


    // 获取数据集详情
    detailDatasets() {
      this.getSpaceId();
      const dataset_id = this.$route.params.id;
      DatasetService.getDetail(this.spaceId, dataset_id).then((res) => {
        this.info = res.data.data;
      });
    },

    getSpaceId() {
      this.spaceId = this.space.id;
    },
    // 删除数据集
    deleteConfirm(row) {
      const { last } = this.$route.params;
      const text = last ? '删除数据集中最后一个版本会将该数据集一起删除，您确定删除吗？' : `您确定删除数据集版本 [${row.version}] 吗？`;
      this.$confirm(text, "删除", {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
        closeOnClickModal: false,
        // center: true,
      }).then(() => {
        this.deleteDataset(row.id);
      }).catch(() => {
        this.$message({
          type: 'info',
          message: '已取消删除'
        });
      });
    },

    deleteDataset(datasetId) {
      DatasetService.deleteVersion(this.spaceId, datasetId).then(() => {
        this.$message({
          showClose: true,
          message: '删除成功！',
          type: 'success'
        });
        this.$router.go(-1);
      });
    },
    async download() {
      // const win = window.open();
      const r = await DatasetService.download(this.spaceId, this.info.id);
      const url = `${this.baseUrl}${r.data.data.download_url}`;
      // console.log(url);
      window.open(url);
      // win.location.href = url;
      // setTimeout(() => {
      //   win.close();
      // }, 200);

    }
  },
};
