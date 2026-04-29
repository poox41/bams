<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-12 17:17:25
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-22 10:25:44
-->
<!--
 * @Author: your name
 * @Date: 2022-01-04 13:22:19
 * @LastEditTime: 2022-01-05 15:52:47
 * @LastEditors: Please set LastEditors
 * @Description: 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
 * @FilePath: \dap_ui\src\view\pages\tag\tag-list-detail\index.vue
-->
<template>
  <div class="tag_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">{{name}}<span class="gray"> · {{taggroupCount}}</span></div>
        <div class="createBtn" @click="openCreTaggroup"  v-permission:TagList="'label.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>

      <el-input @change="reset" @keyup.enter.native="search(1)" maxlength="45" prefix-icon="el-icon-search" placeholder="搜索标签名称" class="search" size="small" v-model="searchInput" />
    </div>

    <!-- 标签组列表 -->
    <div class="table_list">
        <el-table :default-sort="{prop: 'label_name', order: 'ascending'}"   class="table_module" :data="taggroups" :empty-text="emptyText" style="width: 100%">
          <el-table-column :show-overflow-tooltip="true" prop="label_name" label="标签名称">
          </el-table-column>
          <el-table-column label="操作" width="400">
            <template slot-scope="scope">
              <div class="check_box">
                <el-button @click="openEditTaggroup(scope.row)" type="primary" size="mini" v-permission:TagList="'label.manage'">编辑</el-button>
                <el-button @click="deleteConfirm(scope.row)" type="danger" size="mini" v-permission:TagList="'label.manage'">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      <!-- </div> -->

    </div>

    <!-- 分页器 -->
    <div class="pagination" v-show="taggroupCount">
      <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="taggroupCount" :currentPage="curPage" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
    <!-- dialogs -->
    <create-taggroup :taggroup='currentTaggroup' :creTagVisible="creTagShow" :editType="editType" @closeDialog="closeCreTaggroup" @createTag="createTaggroup" @editTag="editTaggroup">
    </create-taggroup>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
