/*
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-12 14:56:51
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-01-27 12:43:32
 */

import { get } from 'vuex-pathify';
import Vue from 'vue';

// api

import AnnotationService from '@/services/annotation.service';

export default {
  name: 'Annotation',

  data() {
    return {
      spaceId: '',
      taggroups: [
      //   {
      //     updated_at: '1640938719.9070699215',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb03',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '8376afb8-767b-4034-b163-fce5cd11c8df',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //       {
      //         user_name: '111',
      //         user_id: '1513a533-5ae3-4952-a807-5a6dcee828cb',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938617.2790899277',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb02',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '3cc2ce57-fe15-4e01-89e7-ef340e7c29f7',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938222.5267899036',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb01',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '43903ca3-61f6-4cc1-8154-769b5b7bef1c',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938719.9070699215',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb03',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '8376afb8-767b-4034-b163-fce5cd11c8df',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //       {
      //         user_name: '111',
      //         user_id: '1513a533-5ae3-4952-a807-5a6dcee828cb',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938617.2790899277',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb02',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '3cc2ce57-fe15-4e01-89e7-ef340e7c29f7',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938222.5267899036',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb01',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '43903ca3-61f6-4cc1-8154-769b5b7bef1c',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938719.9070699215',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb03',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '8376afb8-767b-4034-b163-fce5cd11c8df',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //       {
      //         user_name: '111',
      //         user_id: '1513a533-5ae3-4952-a807-5a6dcee828cb',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938617.2790899277',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb02',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '3cc2ce57-fe15-4e01-89e7-ef340e7c29f7',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938222.5267899036',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb01',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '43903ca3-61f6-4cc1-8154-769b5b7bef1c',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938719.9070699215',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb03',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '8376afb8-767b-4034-b163-fce5cd11c8df',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //       {
      //         user_name: '111',
      //         user_id: '1513a533-5ae3-4952-a807-5a6dcee828cb',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938617.2790899277',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb02',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '3cc2ce57-fe15-4e01-89e7-ef340e7c29f7',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //     ],
      //   },
      //   {
      //     updated_at: '1640938222.5267899036',
      //     workspace_name: 'xmb_workspace_t1',
      //     name: 'xmb01',
      //     manager: 'admin',
      //     data_workspace_id: '9233e752-e846-476f-a6b5-985f1e1fd0b6',
      //     id: '43903ca3-61f6-4cc1-8154-769b5b7bef1c',
      //     workers: [
      //       {
      //         user_name: 'aaa',
      //         user_id: 'd441beb7-0036-4509-823b-8190d3486940',
      //       },
      //     ],
      //   },
      ],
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
      this.listAnnotation();
    },

    // get list
    listAnnotation() {
      this.getSpaceId();
      const data = {
        space_id: this.spaceId,
        id: this.$route.params.id,
        limit: this.pageSize,
        page: this.curPage,
      };
      AnnotationService.list(data).then((res) => {
        console.log(res);
        this.taggroups = res.data;
        for (let i = 0; i < this.taggroups.length; i += 1) {
          this.taggroups[i].workers_name = this.taggroups[i].workers.map(item => item.username);
          this.taggroups[i].workers_name = this.taggroups[i].workers_name.join(",");
          // this.taggroups[i].workers_name = this.taggroups[i].workers_name.toString();
        }
        // this.taggroupCount = res.data.length;
        this.taggroupCount = res.total_count;
        // this.handleCurrentChange(1);
      });
    },

    getSpaceId() {
      this.spaceId = this.space.id;
    },

    // 分页
    handleCurrentChange(page) {
      this.curPage = page;
      if (!this.searchInput) {
        this.listAnnotation();
      } else {
        this.search(page);
      }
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
        id: this.$route.params.id,
        limit: this.pageSize,
        page: this.curPage,
        name: this.searchInput,
      };
      AnnotationService.list(data).then((res) => {
        this.taggroups = res.data;
        for (let i = 0; i < this.taggroups.length; i += 1) {
          this.taggroups[i].workers_name = this.taggroups[i].workers.map(item => item.username);
          this.taggroups[i].workers_name = this.taggroups[i].workers_name.join(",");
          // this.taggroups[i].workers_name = this.taggroups[i].workers_name.toString();
        }
        this.taggroupCount = res.total_count;
      });
    },

    // 协作任务详情
    openTaskDetail(row) {
      this.$router.push({
        name: 'TeamTaksDetail',
        params: {
          id: row.data_workspace_id,
          annotationId: row.id
        }
      });
    }
  },
};
