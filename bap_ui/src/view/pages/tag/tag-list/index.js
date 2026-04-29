import { get } from 'vuex-pathify';
import Vue from 'vue';

// api
import TagGroupService from '@/services/taggroup.service';

// dialogs
import CreateTaggroup from '../../dialogs/create-taggroup.vue';

export default {
  name: 'TaggropuList',

  components: {
    CreateTaggroup,
  },

  data() {
    return {
      spaceId: '',
      taggroups: [],
      creTagShow: false,
      editType: 'create',
      taggroupCount: 0,
      curPage: 1,
      pageSize: 10,
      emptyText: '暂无数据',
      currentTaggroup: {},
      currentPageData: [],
      searchInput: '',
    };
  },

  created() {
    this.init();
  },

  computed: {
    ...get('space/*'),
  },

  methods: {
    reset(v) {
      if (!v) {
        this.search();
      }
    },
    init() {
      this.$_unitDate = Vue.filter('unix_date');
      this.$_unitType = Vue.filter('dataset_type');
      this.listTaggroup();
    },

    // dialog
    openCreTaggroup() {
      this.editType = 'create';
      this.creTagShow = true;
    },
    closeCreTaggroup() {
      this.creTagShow = false;
      this.currentTaggroup = {};
    },
    openEditTaggroup(taggroup) {
      this.$router.push({
        name: 'TagListDetail',
        params: {
          id: taggroup.id,
          name: taggroup.label_group_name,
        },
      });
    },
    editTaggroup(taggroup, taggroupId) {
      this.creTagShow = false;
      TagGroupService.update(this.spaceId, taggroupId, taggroup).then(() => {
        this.$message({
          showClose: true,
          message: '标签组信息修改成功！',
          type: 'success',
        });
        this.listTaggroup();
      });
    },

    // get list
    listTaggroup() {
      this.getSpaceId();
      const data = {
        space_id: this.spaceId,
        limit: this.pageSize,
        page: this.curPage,
      };
      TagGroupService.list(data).then((res) => {
        this.taggroups = res.data;
        this.taggroupCount = res.total_count;
      });
    },

    getSpaceId() {
      this.spaceId = this.space.id;
    },

    // create taggroup
    createTaggroup(taggroup) {
      this.creTagShow = false;
      TagGroupService.create(this.spaceId, taggroup).then(() => {
        this.$message({
          showClose: true,
          message: '标签组创建成功！',
          type: 'success',
        });
        this.listTaggroup(); // 创建完之后刷新
      });
    },

    // delete taggroup
    deleteConfirm(taggroup) {
      const curData = taggroup;
      this.$confirm(
        `您确定删除标签组[${curData.label_group_name}]吗?`,
        '删除标签组',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning',
          closeOnClickModal: false,
        }
      )
        .then(() => {
          this.deleteTaggroup(taggroup.id);
        })
        .catch(() => {});
    },
    deleteTaggroup(taggroupId) {
      TagGroupService.delete(this.spaceId, taggroupId).then(() => {
        this.$message({
          showClose: true,
          message: '标签组删除成功',
          type: 'success',
        });
        this.curPage = 1;
        this.listTaggroup();
      });
    },

    // 分页
    // handleCurrentChange(page) {
    //   this.curPage = page;
    //   this.listTaggroup();
    // },
    handleCurrentChange(page) {
      this.curPage = page;
      if (!this.searchInput) {
        this.listTaggroup();
      } else {
        this.search(page);
      }
  },
    // 计算分页
    calcPageNumber(pageNum) {
      const arr = [];
      arr[0] = this.pageSize * (pageNum - 1);
      arr[1] = this.pageSize * pageNum;
      return this.taggroups.slice(arr[0], arr[1]);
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
    dataFormat(row) {
      return this.$_unitType(row.data_type);
    },

    // 搜索
    search(page) {
      this.getSpaceId();
      if (page) {
        this.curPage = page;
      } else {
        this.curPage = 1;
      }
      const data = {
        space_id: this.spaceId,
        limit: this.pageSize,
        page: this.curPage,
        label_group_name: this.searchInput,
      };
      TagGroupService.list(data).then((res) => {
        this.taggroups = res.data;
        this.taggroupCount = res.total_count;
      });
    },
  },
};
