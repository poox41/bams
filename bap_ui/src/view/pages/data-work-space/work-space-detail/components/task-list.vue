<!--
 * @Description: 左侧列表
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-01-14 16:00:22
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-09 15:23:20
-->
<template>
  <div class="content-task-list">
    <div class="task-list-container">
      <el-collapse accordion v-model="activeCollapse">
        <div v-for="(item) in annotationListShow" :key="item.id">
          <!-- 工作台 -->
          <el-collapse-item name="workspace" v-show="item.task_type === 'workspace'">
            <template slot="title">
              <div class="list-item" :class="item.active && 'list-item-active'" @click="checkTask(item.id, item.name, 'workspace')">
                <i class="newiconfont icon-gongzuoqu item-icon"></i>
                <span>{{item.name}}</span>
              </div>
            </template>
          </el-collapse-item>
          <!-- 标注任务 -->
          <el-collapse-item :name="`alone${item.id}`" v-show="item.task_type === 'alone'">
            <template slot="title">
              <div class="list-item" :class="item.active && 'list-item-active'" @click="checkTask(item.id, item.name, `alone${item.id}`)">
                <i class="newiconfont icon-biaozhurenwu item-icon"></i>
                <span>{{item.name}}</span>
              </div>
            </template>
            <div class="list-item-content" v-show="item.active" v-loading="taskDetailLoading">
              <div class="content-list">
                <p class="list-label">数据类型</p><p class="list-data">{{annotationDetail.data_type | data_type_filter}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">标注类型</p><p class="list-data">{{annotationDetail.annotation_type | annotation_type_filter}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">已标注</p><p class="list-data">{{annotationDetail.annotated}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">未标注</p><p class="list-data">{{annotationDetail.total - annotationDetail.annotated}}</p>
              </div>
              <div class="content-list content-list-tags">
                <p class="list-label">标签</p>
                <div class="list-tags" v-if="annotationDetail.label_used" :style="{...calcHeight(annotationDetail.showTagAll)}">
                  <el-tag
                    class="tag-item"
                    size="small"
                    @click="selectTags(tag)"
                    v-for="tag in tagsGroup"
                    :key="tag.name"
                    :type="tag.type">
                    {{tag.name}}
                  </el-tag>
                </div>
                <p class="list-oper" v-if="tagsGroup.length" @click="operShowTag(annotationDetail)"><i :class="annotationDetail.showTagAll ? 'el-icon-arrow-up' : 'el-icon-arrow-down'"></i></p>
              </div>
            </div>
          </el-collapse-item>
          <!-- 协作任务 -->
          <el-collapse-item :name="`collaboration${item.id}`" v-show="item.task_type === 'collaboration'">
            <template slot="title">
              <div class="list-item"  :class="item.active && 'list-item-active'" @click="checkTask(item.id, item.name, `collaboration${item.id}`)">
                <i class="newiconfont icon-xiezuorenwu item-icon"></i>
                <span>{{item.name}}</span>
              </div>
            </template>
            <!-- 协作标注任务负责人 -->
            <div class="list-item-content" v-loading="taskDetailLoading" v-show="item.active && isAnnotationAdmin(annotationDetail.manager)">
              <div class="content-list">
                <p class="list-label">数据类型</p><p class="list-data">{{annotationDetail.data_type | data_type_filter}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">标注类型</p><p class="list-data">{{annotationDetail.annotation_type | annotation_type_filter}}</p>
              </div>
              <div class="content-list content-list-tags">
                <p class="list-label">协作进度</p>
                <div class="list-progress">
                  <p class="progress-item" v-for="progressItem in annotationDetail.workers" :key="progressItem.id">
                    <i class="newiconfont icon-geren user-icon"></i>&nbsp;
                    <span class="item-user">{{progressItem.username}}</span>
                    <span>{{`(${progressItem.annotated} / ${progressItem.total})`}}</span>
                  </p>
                </div>
              </div>
              <div class="content-list content-list-tags">
                <p class="list-label">标签</p>
                <div class="list-tags" v-if="annotationDetail.label_used" :style="{...calcHeight(annotationDetail.showTagAll)}">
                  <el-tag
                    class="tag-item"
                    size="small"
                    @click="selectTags(tag)"
                    v-for="tag in tagsGroup"
                    :key="tag.name"
                    :type="tag.type">
                    {{tag.name}}
                  </el-tag>
                </div>
                <p class="list-oper" v-if="tagsGroup.length" @click="operShowTag(annotationDetail)"><i :class="annotationDetail.showTagAll ? 'el-icon-arrow-up' : 'el-icon-arrow-down'"></i></p>
              </div>
            </div>
            <!-- 协作标注任务协作者 -->
            <div class="list-item-content" v-loading="taskDetailLoading" v-show="item.active && !isAnnotationAdmin(annotationDetail.manager)">
              <div class="content-list">
                <p class="list-label">数据类型</p><p class="list-data">{{annotationDetail.data_type | data_type_filter}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">标注类型</p><p class="list-data">{{annotationDetail.annotation_type | annotation_type_filter}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">负责人</p><p class="list-data">{{annotationDetail.manager}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">协作人</p><p class="list-data-align">{{annotationDetail.workers | workers_filter}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">已标注</p><p class="list-data">{{annotationDetail.annotated}}</p>
              </div>
              <div class="content-list">
                <p class="list-label">未标注</p><p class="list-data">{{annotationDetail.total - annotationDetail.annotated}}</p>
              </div>
              <div class="content-list content-list-tags">
                <p class="list-label">标签</p>
                <div class="list-tags" v-if="annotationDetail.label_used" :style="{...calcHeight(annotationDetail.showTagAll)}">
                  <el-tag
                    class="tag-item"
                    size="small"
                    @click="selectTags(tag)"
                    v-for="tag in tagsGroup"
                    :key="tag.name"
                    :type="tag.type">
                    {{tag.name}}
                  </el-tag>
                </div>
                <p class="list-oper" v-if="tagsGroup.length" @click="operShowTag(annotationDetail)"><i :class="annotationDetail.showTagAll ? 'el-icon-arrow-up' : 'el-icon-arrow-down'"></i></p>
              </div>
            </div>
          </el-collapse-item>
        </div>
      </el-collapse>
    </div>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import tools from '@/tools'; // eslint-disable-line
import WorkSpaceService from '@/services/work-space.service';

export default {
  props: {
    annotationList: { type: Array, default: () => [] },
    activeItem: { type: String, default: 'workspace' }
  },
  data() {
    return {
      activeCollapse: '',
      annotationListShow: [],
      annotationDetail: {},
      taskDetailLoading: false, // 获取任务详情
      tags: [],
      tagsGroup: [],
      saveId: ''
    };
  },
  computed: {
    ...get('space/*'),
    ...get('auth/*'),
    // 协作任务是否为负责人
    isAnnotationAdmin() {
      return function(user) { // eslint-disable-line
        // return user === this.userInfo.username;
        const isCanManage = tools.utils.getBtnPermission('DataWorkSpaceList', 'annotation.manage');
        return isCanManage;
      };
    },
    calcHeight() {
      return function(tag) { // eslint-disable-line
        return tag ? { height: 'auto', overflow: 'inherit' } : { height: '30px', overflow: 'hidden' };
      };
    }
  },
  watch: {
    annotationList: {
      immediate: true,
      handler(data) {
        this.annotationListShow = data;
      },
    },
    activeItem: {
      immediate: true,
      handler(data) {
        this.activeCollapse = data;
      },
    }
  },
  created() {
    this.annotationListShow = this.annotationList;
  },
  methods: {
    // 查看标注任务
    checkTask(id, name, collapse) { // eslint-disable-line
      if (this.saveId === id) {
        return;
      }
      // this.activeCollapse = collapse;
      this.tagsGroup = [];
      this.saveId = id;
      this.$emit('toCheckTask', id, name);
      // 标注任务显示互斥操作
      this.annotationListShow.forEach((annotationItem) => {
        annotationItem.id === id ? annotationItem.active = true : annotationItem.active = false; // eslint-disable-line
      });
      // 获取标注详情
      if (id !== 'workspace') {
        this.getDetail(id);
      } else {
        this.$emit('toCheckTAdmin', 'workspace', {});
      }
    },
    // 获取标注详情
    getDetail(id) {
      this.taskDetailLoading = true;
      WorkSpaceService.getAnnotationDetail(this.space.id, id).then((res) => {
        res.data.showTagAll = false;
        this.annotationDetail = res.data;
        const labelGroup = [];
        if (res.data.label_used) {
          res.data.label_used.labels.forEach((labelItem) => {
            const item = {
              name: labelItem,
              type: 'info'
            };
            labelGroup.push(item);
          });
        }
        this.tagsGroup = labelGroup;
        this.$emit('toCheckTAdmin', res.data.annotation_type, res.data);
      }).finally(() => {
        this.taskDetailLoading = false;
      });
    },
    // 标签选择
    selectTags(tag) {
      tag.type = tag.type === 'info' ? '' : 'info'; // eslint-disable-line
      const tagsSelected = this.tagsGroup.filter(item => item.type === '');
      this.$emit('tagsSelect', tagsSelected.map(item => item.name).join(','));
    },
    // 查看所有标签
    operShowTag(row) {
      row.showTagAll = !row.showTagAll; // eslint-disable-line
    }
  }
};
</script>
<style lang="scss" scoped>
// 左侧
  .content-task-list {
    width: 300px;
    padding-top: 20px;
    height: calc(100vh - 225px);
    overflow: hidden;
    border-right: 1px solid #ECECEC;
    .task-list-container {
      height: 100%;
      overflow: scroll;
    }
     // 左侧单任务项
    .list-item {
      width: 100%;
      height: 40px;
      line-height: 40px;
      padding-left: 21px;
      font-size: 14px;
      color: #909395;
      cursor: pointer;
    }
    .list-item:hover{
      background-color: #08CA8E;
      color: #fff;
    }
    .list-item-active, .list-item-active:hover {
      background-color: #18B073;
      color: #fff;
    }
    .item-icon {
      margin-right: 10px;
      font-size: 13px;
    }
    .list-item-content {
      padding: 5px 10px 10px 20px;
      font-size: 14px;
      background-color: #FAFAFA;
      // min-height: 200px;
      .content-list {
        display: flex;
        align-items:center;
        margin-top: 10px;
        .list-label {
          width: 90px;
        }
        .list-data {
          width: 180px;
          color: #909395;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .list-data-align {
          width: 180px;
          color: #909395;
          white-space: wrap;
          word-wrap:break-word;
        }
      }
      .content-list-tags {
        align-items: flex-start;
        .list-tags {
          width: 180px;
          .tag-item {
            cursor: pointer;
            margin: 0 2px 4px 0;
            user-select: none;
          }
          .el-tag--info:hover {
            background-color: #ebebeb;
          }
        }
        .list-oper {
          width: 14px;
          font-size: 14px;
          color: #18B073;
          cursor: pointer;
        }
        .list-progress {
          width: 180px;
          .progress-item {
            width: 160px;
            font-size: 12px;
            padding: 4px 7px;
            background-color: #f4f4f5;
            border-color: #e9e9eb;
            color: #909399;
            margin-bottom: 10px;
            white-space: wrap;
            .user-icon {
              font-size: 10px;
            }
            .item-user {
              margin-right: 6px;
            }
          }
        }
      }
    }
  }
  // 左侧手风琴效果
  /deep/ .el-collapse-item__arrow {
    display: none;
  }
  /deep/ .el-collapse-item__content {
    padding-bottom: 0;
  }
  /deep/ .el-collapse-item__header, /deep/ .el-collapse-item__wrap, /deep/ .el-collapse {
    border: none;
  }
  /deep/ .el-collapse-item__header {
    height: 40px;
    line-height: 40px;
  }
</style>
