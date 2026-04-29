import { get } from 'vuex-pathify';
// api
import CostService from '@/services/cost.service';

export default {
  name: 'CostManage',

  data() {
    return {
      spaceId: '',
      activeName: 'user',
      currentPage: 1,
      PDFurl: '',
      EXCELurl: '',
      costList: [],
      trainCount: 0,
      pageSize: 20,
    };
  },

  computed: {
    ...get('space/*'),

    currentCostList() {
      if (this.trainCount) {
        const startIndex = (this.currentPage - 1) * this.pageSize;
        const endIndex = this.currentPage * this.pageSize;
        return this.costList.slice(startIndex, endIndex);
      }
      return [];
    },
  },

  created() {
    this.init();
  },

  methods: {
    init() {
      this.spaceId = this.space.id;
      this.getCostList();
      this.getPdfUrl();
      this.getExcelUrl();
    },

    getCostList() {
      CostService.list(this.spaceId).then((res) => {
        this.trainCount = res.length;
        this.costList = res;
      });
    },

    getPdfUrl() {
      CostService.getPdfUrl(this.spaceId).then((res) => {
        this.PDFurl = res.assess_url;
      });
    },

    getExcelUrl() {
      CostService.getExcelUrl(this.spaceId).then((res) => {
        this.EXCELurl = res.assess_url;
      });
    },

    // 分页
    handleCurrentChange(currentPage) {
      this.currentPage = currentPage;
    },

    // 加工GPU时长
    timeFormat(row) {
      const min = Math.round(row.gpu_time);
      const text = `${min}min`;
      return text;
    },

    totalPriceFormat(row) {
      const totalPrice = Math.round(row.total_price * 100) / 100;
      return totalPrice;
    },
  },
};
