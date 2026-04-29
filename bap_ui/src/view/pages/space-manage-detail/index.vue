<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-27 10:41:52
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-28 17:06:43
-->
<template>
  <div class="dataset_list_box">
    <el-tabs v-model="activeName">
      <el-tab-pane label="设置" name="setting">
        <div class="setting-content">
          <el-form :model="form" :rules="rules" label-width="100px" ref="form" @submit.native.prevent class="setting-form">
            <el-form-item label="租户名称">
              <el-input v-model="form.name" size="small" disabled maxlength="45" placeholder="请输入租户名称">
              </el-input>
            </el-form-item>
            <el-form-item label="描述">
              <el-input v-model="form.description" :rows="5" :disabled="form.short_name === 'defaultorganization'" type="textarea" size="small" placeholder="请输入描述">
              </el-input>
            </el-form-item>
          </el-form>
          <div class="setting-btn">
            <el-button size="small" type="danger" :disabled="form.short_name === 'defaultorganization'" @click="delTenant">删除租户</el-button>
            <el-button size="small" type="primary" :disabled="form.short_name === 'defaultorganization'" @click="updateTenant">保存</el-button>
          </div>
        </div>

      </el-tab-pane>
      <el-tab-pane label="成员列表" name="user">
        <div class="head-form">
          <!-- 标题栏 -->
          <div class="title_box">
            <el-button type="primary" class="title_btn" size="mini" @click="openCreDataset"><i class="iconfont icon-add"></i>添加成员</el-button>
            <!-- <div class="text">{{$route.params.breadLabel}}<span class="gray"> · {{datasetCount}}</span></div>
            <div class="createBtn" @click="openCreDataset">
              <i class="iconfont icon-add"></i>
            </div> -->
          </div>
          <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索成员" class="search" size="small" />
          <!-- <el-button size="small" type="primary" @click="edit($route.params.id)">编辑</el-button> -->
          <!-- <el-button size="small" @click="deleteConfirm($route.params.id)">删除租户</el-button> -->

        </div>

        <!-- 成员列表 -->
        <div class="table_list">
          <div class="table_module">
            <el-table :data="datasets" :empty-text="emptyText" style="width: 100%">
              <el-table-column show-overflow-tooltip v-for="i in columns" :key="i.key" :prop="i.key" :label="i.name" :sortable="i.sortable" :formatter="i.formatter">
              </el-table-column>
              <el-table-column label="操作" width="200">
                <template slot-scope="scope">
                  <div class="check_box">
                    <el-button @click="deleteVersion(scope.row.id)" :disabled="form.short_name === 'defaultorganization' && scope.row.username === 'admin'" type="danger" size="mini">移除</el-button>
                  </div>
                </template>
              </el-table-column>
            </el-table>
          </div>

        </div>

        <!-- 分页器 -->
        <div class="pagination" v-show="datasetCount">
          <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="datasetCount" :currentPage="curPage" @current-change="handleCurrentChange">
          </el-pagination>
        </div>
      </el-tab-pane>
      <el-tab-pane label="项目组" name="project">
        <div class="head-form">
          <!-- 标题栏 -->
          <div class="title_box">
            <el-button type="primary" class="title_btn" size="mini" @click="openSpace"><i class="iconfont icon-add"></i>添加项目组</el-button>
          </div>
          <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索项目组简称" class="search" size="small" />

        </div>

        <!-- 项目组列表 -->
        <div class="table_list">
          <div class="table_module">
            <el-table :data="projectList" :empty-text="emptyText" style="width: 100%">
              <el-table-column show-overflow-tooltip prop="name" label="项目组名称">
              </el-table-column>
              <el-table-column show-overflow-tooltip prop="short_name" label="简称">
              </el-table-column>
              <el-table-column label="资源配额" align="left">
                <template slot-scope="scope">
                  <span>CPU：{{Number(scope.row.cpu)}}核，</span>
                  <span>内存：{{Number(scope.row.memory)}}G，</span>
                  <span>GPU：{{Number(scope.row.gpu)}}张，</span>
                  <span>任务数：{{Number(scope.row.task_count)}}个</span>
                </template>
              </el-table-column>
              <el-table-column show-overflow-tooltip prop="created_at" label="创建时间" :formatter="createDateFormat" sortable>
              </el-table-column>
              <el-table-column label="操作" width="200">
                <template slot-scope="scope">
                  <div class="check_box">
                    <el-button @click="openEditDataset(scope.row)" type="primary" size="mini">详情</el-button>
                    <el-button @click="delSpace(scope.row.id)" type="danger" size="mini">删除</el-button>
                  </div>
                </template>
              </el-table-column>
            </el-table>
          </div>

        </div>

        <!-- 分页器 -->
        <div class="pagination" v-show="projectCount">
          <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="projectCount" :currentPage="curPage" @current-change="handleCurrentChange">
          </el-pagination>
        </div>
      </el-tab-pane>
    </el-tabs>
    <!-- dialogs -->
    <add-member ref="usernameDialog" :tenantId="tenantId" :hasRole="false" :editType="editType" :usernameData="curUserItem" @createData="createData" @editData="editData" @close="closeDialog">
    </add-member>
    <create-space ref="spaceDialog" :spaceData="{}" @create="checkSpaceStatus">
    </create-space>
  </div>
</template>

<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
