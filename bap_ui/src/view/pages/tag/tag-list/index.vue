<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-01-12 17:17:25
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-22 10:25:31
-->

<template>
  <div class="tag_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">标签组列表<span class="gray"> · {{taggroupCount}}</span></div>
        <div class="createBtn" @click="openCreTaggroup"  v-permission:TagList="'label.manage'">
          <i class="iconfont icon-add"></i>
        </div>
      </div>

      <el-input @change="reset" @keyup.enter.native="search(1)" maxlength="45" v-model="searchInput" prefix-icon="el-icon-search" placeholder="搜索标签组名称" class="search" size="small" />
    </div>

    <!-- 标签组列表 -->
    <div class="table_list">
        <el-table class="table_module" :data="taggroups" :empty-text="emptyText" style="width: 100%">
          <el-table-column  :show-overflow-tooltip="true" prop="label_group_name" label="标签组名称">
          </el-table-column>
          <el-table-column prop="label_count" label="标签个数">
          </el-table-column>
          <el-table-column :show-overflow-tooltip="true" prop="description" label="描述">
          </el-table-column>
          <el-table-column prop="created_at" :formatter="createDateFormat"  label="创建时间" sortable>
          </el-table-column>
          <el-table-column label="操作" width="300">
            <template slot-scope="scope">
              <div class="check_box">
                <el-button @click="openEditTaggroup(scope.row)" type="primary" size="mini" v-permission:TagList="'label.query'">详情</el-button>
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
    <create-taggroup :taggroup='currentTaggroup' :creTagVisible="creTagShow" :editType="editType" @closeDialog="closeCreTaggroup" @createTag="createTaggroup" @editDat="editTaggroup">
    </create-taggroup>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
