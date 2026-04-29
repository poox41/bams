/*
 * @Author: your name
 * @Date: 2022-01-04 16:43:32
 * @LastEditTime: 2022-03-10 18:36:02
 * @LastEditors: liuhongbin
 * @Description: 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 * @FilePath: \dap_ui\src\view\pages\tag\tag-list-detail\index.js
 */

import { get } from 'vuex-pathify';
import Vue from 'vue';

// api
import TagGroupService from '@/services/taggroup.service';

// dialogs
import CreateTaggroup from '../../dialogs/create-tag.vue';

export default {
    name: 'TaggropuList',

    components: {
        CreateTaggroup,
    },

    data() {
        return {
            name: '',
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
            searchInput: "",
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
            this.name = this.$route.params.name;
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
            this.editType = 'edit';
            this.creTagShow = true;
            this.currentTaggroup = taggroup;
        },
        editTaggroup(taggroup) {
            this.creTagShow = false;
            TagGroupService.update(this.spaceId, taggroup.id, taggroup.label_name, this.$route.params.id).then(() => {
                this.$message({
                    showClose: true,
                    message: '标签信息修改成功！',
                    type: 'success'
                });
                this.listTaggroup();
            });
        },

        // get list
        listTaggroup() {
            this.getSpaceId();
            const data = {
              space_id: this.spaceId,
              id: this.$route.params.id,
              limit: this.pageSize,
              page: this.curPage,
            };
            TagGroupService.listDetail(data).then((res) => {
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
            TagGroupService.createDetail(this.spaceId, taggroup.label_name, this.$route.params.id).then(() => {
                this.$message({
                    showClose: true,
                    message: "标签创建成功！",
                    type: 'success'
                });
                this.listTaggroup();// 创建完之后刷新
            });
        },

        // delete taggroup
        deleteConfirm(taggroup) {
            const curData = taggroup;
            console.log(taggroup);
            this.$confirm(`您确定删除标签[${curData.label_name}]吗?`, "删除标签", {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning',
                closeOnClickModal: false,
            }).then(() => {
                this.deleteTaggroup(taggroup.id);
            }).catch(() => {
            });
        },
        deleteTaggroup(taggroupId) {
            console.log(taggroupId);
            TagGroupService.deleteDetail(this.spaceId, taggroupId).then(() => {
                this.$message({
                    showClose: true,
                    message: '标签删除成功',
                    type: 'success'
                });
                this.curPage = 1;
                this.listTaggroup();
            });
        },

        // 分页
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
              id: this.$route.params.id,
              label_name: this.searchInput,
              limit: this.pageSize,
              page: this.curPage,
            };
            TagGroupService.listDetail(data).then((res) => {
                this.taggroups = res.data;
                this.taggroupCount = res.total_count;
            });
        },
    }
};
