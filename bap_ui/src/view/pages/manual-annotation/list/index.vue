<!--
 * @Description: 数据标注详情列表
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-12 10:35:45
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-01-19 14:41:02
-->
<template>
  <div class="manual-annotation-detail-list">
    <!-- <i class="el-icon-back back-icon" @click="back">&nbsp;返回</i> -->
    <div class="detail-list-container">
      <!-- 筛选项 -->
      <el-form :model="searchForm" label-width="100px" ref="form" label-position='left' class="search-form">
        <el-form-item label="是否有标注：" class="search-form-mark">
          <el-select size="small" v-model="searchForm.type" @change="debounceThumbnailSearch" placeholder="请选择是否有标注">
            <el-option v-for="(item, index) in markList" :key="index" :label="item.name" :value="item.value">
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="已选择标签：">
          <el-tag v-for="tag in tagsSelected" :key="tag" closable type="info" @close="handleClose(tag)">
            {{tag}}
          </el-tag>
        </el-form-item>
      </el-form>
      <!-- content -->
      <div class="detail-list-content">
        <div class="list-content-search">
          <div class="content-search-top">
            <div class="search-label-title">
              <p>标签栏</p>
              <!-- <p>
                <el-button type="primary" size="mini" @click="createLabel">添加标签</el-button>
                <el-button type="danger" size="mini" @click="deleteLabel">删除标签</el-button>
              </p> -->
            </div>
          </div>
          <div class="content-tags-search">
            <el-input placeholder="请输入标签名称" prefix-icon="el-icon-search" @input="searchTag" size="small">
            </el-input>
            <p>根据图片内容，选择标签</p>
          </div>
          <div class="tags-list" v-loading="tagsLoading">
            <div class="tags-list-container">
              <p>标签名</p>
              <div class="tags-list-content">
                <div v-for="item in tagsList" :key="item" @click="chooseTags(item)">{{item}}</div>
              </div>
            </div>
          </div>
        </div>
        <div class="list-content">
          <p class="operate-btn">
            <el-button type="primary" size="mini" @click="downloadResult">下载标注结果</el-button>
            <el-button type="primary" size="mini" @click="publishDataset">发布数据集</el-button>
            <el-button type="primary" size="mini" @click="queryThumbnailList">刷新</el-button>
          </p>
          <div class="content-pic-container" v-loading="picLoading">
            <div class="list-content-pic-container">
              <div class="list-content-pic">
                <div class="content-pic-item" v-for="item in annotationData" :key="item.id" @click="toAnnotation(item)">
                  <!-- <img src="imageLoading" /> -->
                  <img :src="item.thumbnail_path ? urlImage(item.thumbnail_path) : imageLoading" />
                  <!-- <p class="pic-name">{{item.name}}</p> -->
                  <el-tooltip class="item" effect="dark" :content="item.name" placement="top-start">
                    <p class="pic-name">{{item.name}}</p>
                  </el-tooltip>
                  <el-tooltip v-if="item.tags" class="item" effect="dark" :content="item.tags" placement="top-start">
                    <p class="mark-list">{{item.tags}}</p>
                  </el-tooltip>
                </div>
              </div>
            </div>
          </div>
          <!-- 分页器 -->
          <div class="list-content-pagination">
            <el-pagination background layout="total, prev, pager, next, sizes, jumper" :page-sizes="pageSizes" :page-size="limit" :total="total" :currentPage="page" @size-change="handleSizeChange" @current-change="handleCurrentChange"></el-pagination>
          </div>
        </div>
      </div>
    </div>
    <!-- 新建标签 -->
    <CreateLabel ref="labelDialog" :annotationId="annotationId" @toGetTaskTagsList="getTaskTagsList"></CreateLabel>
    <!-- 删除标签 -->
    <DeleteLabel ref="labelDelete" :tagsList="tagsListSave" :annotationId="annotationId" @toGetTaskTagsList="deleteLabelClick"></DeleteLabel>
    <!-- 发布数据集 -->
    <PublishDataset ref="publish" :annotationId="annotationId"></PublishDataset>
  </div>
</template>
<script>
import { get } from 'vuex-pathify';
import { debounce } from 'lodash';
import CreateLabel from '../components/create-label.vue';
import DeleteLabel from '../components/delete-label.vue';
import PublishDataset from './dialog/publish-dataset.vue';
// eslint-disable-next-line
import ManualAnnotationService from '@/services/manual-annotation.service';


export default {
  components: {
    CreateLabel,
    DeleteLabel,
    PublishDataset
  },
  data() {
    return {
      // eslint-disable-next-line
      imageLoading: require('../../../../assets/img/imageLoading.gif'),
      annotationId: '',
      searchForm: {
        type: 'all'
      },
      markList: [
        { name: '全部', value: 'all' },
        { name: '有标注信息', value: 'True' },
        { name: '无标注信息', value: 'False' }
      ],
      tagValue: '',
      tagsList: [], // 标签搜索后列表，前端筛选暂自实现
      tagsListSave: [], // 接口拿回的标签列表
      tagsSelected: [], // 已选择标签
      page: 1,
      limit: 15,
      total: 0,
      annotationData: [], // 缩略图列表
      picLoading: false, // 缩略图loading
      tagsLoading: false,
      pageSizes: [15, 30, 40, 50, 100] // 分页组

    };
  },
  computed: {
    ...get('space/*'),
    urlImage() {
      // eslint-disable-next-line
      return function (val) {
        if (window.location.hostname === 'localhost') {
          const api = process.env.VUE_APP_API_ANNOTATION;
          return `${api}${val}`;
        }
        return `${window.location.origin}${val}`;
      };
    }
  },
  created() {
    this.annotationId = this.$route.params.id;
    // 获取任务标签列表
    this.getTaskTagsList();
    // 分页数据获取调整
    this.dynamicsizes();
    // 获取缩略图
    this.queryThumbnailList();
  },
  methods: {
    // 根据分辨率获取缩略图首屏数据
    dynamicsizes() {
      // 分辨率界限
      const screenBound = [768, 850, 1050, 1180, 1500, 1800, 1920, 999999];
      const index = screenBound.findIndex(item => item > window.screen.width);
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
          pageSizes = [30, 40, 50, 70, 100];
          limit = 30;
          break;
        // 7
        case 6:
          pageSizes = [35, 70, 105, 140, 175];
          limit = 35;
          break;
        // 8
        case 7:
          pageSizes = [40, 80, 120, 160, 200];
          limit = 40;
          break;
        default:
          pageSizes = [15, 30, 40, 50, 100];
          limit = 15;
      }
      this.pageSizes = pageSizes;
      this.limit = limit;
    },
    // 获取缩略图列表
    queryThumbnailList() {
      const params = {
        tags: this.tagsSelected.join(','),
        marked: String(this.searchForm.type),
        offset: this.page > 1 ? (this.page - 1) * this.limit : 0,
        limit: this.limit
      };
      this.picLoading = true;
      ManualAnnotationService.getThumbnailList(this.space.id, this.annotationId, params).then((res) => {
        this.total = res.total;
        this.annotationData = res.data;
      }).finally(() => {
        this.picLoading = false;
      });
    },
    // eslint-disable-next-line
    debounceThumbnailSearch: debounce(function () {
      // 防抖搜索，输入框以及点击标签使用
      this.page = 1;
      this.queryThumbnailList();
    }, 1000),
    // 获取任务标签列表
    getTaskTagsList() {
      this.tagsLoading = true;
      ManualAnnotationService.getTaskTagsList(this.space.id, this.annotationId).then((res) => {
        this.tagsListSave = res.tags;
        this.tagsList = res.tags;
      }).finally(() => {
        this.tagsLoading = false;
      });
    },
    // 任务标签搜索
    searchTag(val) {
      this.tagValue = val;
      this.tagsList = val ? this.tagsListSave.filter(item => item.includes(val)) : this.tagsListSave;
    },
    // 已选择标签删除
    handleClose(tag) {
      this.tagsSelected.splice(this.tagsSelected.indexOf(tag), 1);
      this.debounceThumbnailSearch();
    },
    // 标签添加
    createLabel() {
      this.$refs.labelDialog.show();
    },
    // 删除标签
    deleteLabel() {
      this.$refs.labelDelete.show();
    },
    deleteLabelClick() {
      this.getTaskTagsList();
      this.queryThumbnailList();
    },
    // 标签选择
    chooseTags(val) {
      if (!this.tagsSelected.includes(val)) {
        this.tagsSelected.push(val);
        this.debounceThumbnailSearch();
      }
    },
    // 发布数据集
    publishDataset() {
      this.$refs.publish.show();
    },
    // 缩略图详情-去标注
    toAnnotation(item) {
      this.$router.push({
        name: 'ManualAnnotationDetail',
        params: {
          id: this.annotationId,
          picIndex: item.index
        },
      });
    },
    // 返回table列表页
    back() {
      this.$router.push({
        name: 'ManualAnnotationList'
      });
    },
    downloadResult() {
      if (window.location.hostname === 'localhost') {
        const api = process.env.VUE_APP_API_ANNOTATION;
        window.open(`${api}/v1/spaces/${this.space.id}/annotation_tags/${this.annotationId}/download`);
      } else {
        window.open(`${window.location.origin}/v1/spaces/${this.space.id}/annotation_tags/${this.annotationId}/download`);
      }
    },
    // pagesize修改
    handleSizeChange(pageSize) {
      this.limit = pageSize;
      this.handleCurrentChange(this.page);
    },
    // 分页跳转
    handleCurrentChange(page) {
      this.page = page;
      this.queryThumbnailList();
    }
  }
};
</script>
<style lang="scss" scoped>
.manual-annotation-detail-list {
  .back-icon {
    cursor: pointer;
    color: #3d444f;
    margin-bottom: 10px;
  }
  .detail-list-container {
    background: #fff;
    padding: 20px 0 0 0;
    .search-form {
      padding: 0 20px;
      display: flex;
    }
    .search-form-mark {
      margin-right: 30px;
    }
    .el-tag + .el-tag {
      margin-left: 10px;
    }
    // content
    .detail-list-content {
      display: flex;
      border-top: 1px solid #e4e7ed;
      // height: calc(100vh - 236px);
      // overflow: hidden;
      .list-content-search {
        padding: 20px 0;
        // overflow: scroll;
        height: 100%;
        width: 430px;
        border-right: 1px solid #e4e7ed;
        .content-search-top {
          padding: 0 20px 15px 20px;
          // border-bottom: 1px solid #E4E7ED;
          .search-label-title {
            display: flex;
            align-items: center;
            justify-content: space-between;
          }
        }
        .content-tags-search {
          padding: 15px 20px;
          border-bottom: 1px solid #e4e7ed;
          p {
            text-align: center;
            color: #c0c4cc;
            font-size: 12px;
            margin-top: 10px;
          }
        }
        .tags-list {
          height: calc(100vh - 424px);
          overflow: hidden;
          padding: 15px 15px 0 20px;
          .tags-list-container {
            height: 100%;
            overflow: scroll;
            p {
              font-size: 12px;
              color: #797979;
              margin-left: 10px;
            }
          }
        }
        .tags-list-content {
          div {
            width: 100%;
            height: 40px;
            padding: 0 10px;
            line-height: 40px;
            margin-top: 10px;
            color: gray;
            background-color: rgba(144, 147, 153, 0.1);
            border: 1px solid rgba(144, 147, 153, 0.2);
            border-radius: 3px;
            font-size: 12px;
            cursor: pointer;
            box-sizing: border-box;
          }
        }
      }
      .list-content {
        width: 100%;
        padding: 10px 10px 10px 20px;
        .content-pic-container {
          height: calc(100vh - 327px);
          overflow: hidden;
        }
        .list-content-pic-container {
          height: 100%;
          width: 100%;
          overflow: scroll;
        }
        .operate-btn {
          text-align: right;
          padding-right: 5px;
          height: 35px;
          line-height: 28px;
        }
        .list-content-pic {
          display: flex;
          // justify-content: space-around;
          flex-wrap: wrap;
          .content-pic-item {
            // width: calc(20% - 7px);
            height: 175px;
            border: 1px solid #eee;
            margin: 0 5px 10px 0;
            // padding: 10px 0 0 0;
            cursor: pointer;
            background: #f6f6f7;
            img {
              width: 100%;
              height: 122px;
              background-repeat: no-repeat;
              background-size: contain;
              background-position: center;
            }
            p {
              width: 100%;
              height: 24px;
              line-height: 24px;
              font-size: 14px;
              overflow: hidden;
              text-overflow: ellipsis;
              white-space: nowrap;

              padding: 0 5px;
              box-sizing: border-box;
              // border-top: 1px solid #eee;
            }
            .mark-list {
              font-size: 12px;
              color: #606266;
            }
            .pic-name {
              width: 85%;
              color: #303133;
            }
          }
        }
        .list-content-pagination {
          height: 32px;
          margin-top: 5px;
          text-align: right;
        }
      }
    }
  }
  @media only screen and (max-width: 768px) {
    .content-pic-item {
      width: calc(100% - 7px);
    }
  }
  @media screen and (min-width: 768px) and (max-width: 850px) {
    .content-pic-item {
      width: calc(50% - 7px);
    }
  }
  @media screen and (min-width: 850px) and (max-width: 1050px) {
    .content-pic-item {
      width: calc(33.33% - 7px);
    }
  }
  @media screen and (min-width: 1050px) and (max-width: 1180px) {
    .content-pic-item {
      width: calc(25% - 7px);
    }
  }
  @media screen and (min-width: 1180px) and (max-width: 1500px) {
    .content-pic-item {
      width: calc(20% - 7px);
    }
  }
  @media screen and (min-width: 1500px) and (max-width: 1800px) {
    .content-pic-item {
      width: calc(16.66% - 7px);
    }
  }
  @media screen and (min-width: 1800px) and (max-width: 1920px) {
    .content-pic-item {
      width: calc(14.28% - 7px);
    }
  }
  @media screen and (min-width: 1920px) {
    .content-pic-item {
      width: calc(12.5% - 7px);
    }
  }
}
</style>
