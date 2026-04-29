<template>
  <div class="algorithm_detaill_box">
    <!-- 算法详情介绍card -->
    <div class="head">
      <div class="title">
        <div class="prject_name">{{ algorDetail.name }}</div>
        <div class="type_icon">{{type_name}}</div>
      </div>
      <!-- 右侧功能栏 -->
      <div class="right_box">
        <ul class="button_list" v-if="type === 'notebook'">
          <div class="task_status" v-if="workbenchDetail.workbench_status">
            <span>任务状态：</span>
            <i class="newiconfont icon-Dot-01" :class="statusIcon"></i>
            <span class="result">{{statusName}}</span>
          </div>

          <!-- <li class="item set_config" @click="updateWorkbenchConfirm" v-if="workbenchDetail.workbench_status==='RUNNING'">
            <svg>
              <use xlink:href="#icon_config"></use>
            </svg>修改工作台
          </li> -->
          <div v-if="algorDetail.workbench_id" v-permission:AlgorithmList="'workbench.manage'">
            <li class="item close_config" @click="editCommand('CANCEL')" v-if="workbenchDetail.workbench_status ==='WAITING'">
              <svg>
                <use xlink:href="#icon_workbench_red"></use>
              </svg>取消排队
            </li>
            <li class="item close_config" @click="editCommand('STOP')" v-if="workbenchDetail.workbench_status ==='PENDING' || workbenchDetail.workbench_status ==='RUNNING' || workbenchDetail.workbench_status ==='CREATING'">
              <svg>
                <use xlink:href="#icon_workbench_red"></use>
              </svg>停止工作台
            </li>
            <li class="item close_config" @click="closeWorkbenchConfirm" v-if="workbenchDetail.workbench_status==='STOP' || workbenchDetail.workbench_status==='CANCEL' || workbenchDetail.workbench_status==='SUCCESS' ||  workbenchDetail.workbench_status==='FAILED'">
              <svg>
                <use xlink:href=" #icon_workbench_red">
                </use>
              </svg>关闭工作台
            </li>
            <li class="item set_config" @click="editCommand('WAITING')" v-if="workbenchDetail.workbench_status === 'STOP'">
              <svg>
                <use xlink:href="#icon_config"></use>
              </svg>重启工作台
            </li>
            <!-- <li class="item start_config" @click="resetCreateWorkbench" v-if="workbenchDetail.workbench_status==='stop'">
            <svg>
              <use xlink:href="#icon_workbench"></use>
            </svg>启动工作台
          </li>
          <li class="item start_config" @click="WorkbenchStatus('creating')" v-if="workbenchDetail.workbench_status==='creating'">
            <svg>
              <use xlink:href="#icon_workbench"></use>
            </svg>启动中···
          </li> -->
            <li class="item start_config" @click="startWorkbench" v-if="workbenchDetail.workbench_status==='RUNNING'">
              <svg>
                <use xlink:href="#icon_workbench"></use>
              </svg>打开工作台
            </li>
          </div>

          <!-- <li class="item insufficient" @click="WorkbenchStatus('insufficient')" v-if="workbenchDetail.workbench_status==='WAITING'">
            <svg>
              <use xlink:href="#icon_workbench_red"></use>
            </svg>资源不足，排队中
          </li> -->
          <li class="item set_config" v-permission:AlgorithmList="'workbench.manage'" @click="openWorkbenchConfig" v-if="!algorDetail.workbench_id || workbenchDetail.workbench_status==='READY'">
            <svg>
              <use xlink:href="#icon_config"></use>
            </svg>配置工作台
          </li>
        </ul>
        <ul class="button_list taskBtn" v-else>
          <el-button size="small" type="primary" @click="goProjectList">前往训练</el-button>
        </ul>
      </div>
    </div>

    <div class="algor_detail_info">
      <div class="left_box">

        <!-- <div class="other" v-if="algorDetail.updated_at">
          <div class="item name">更新信息：{{algorDetail.username}}</div>
          <div class="item date">{{algorDetail.updated_at | unix_date}}更新</div>
        </div> -->
        <!-- <div class="intro ellipse_two" v-if="algorDetail.description">算法简介：{{algorDetail.description}}</div> -->
        <!-- 资源配置 -->
        <!-- <ul class="select_list" v-if="workbenchDetail.framework_id">
          <li class="item">{{algorDetail.framework_name}}</li>
          <li class="item dataset">{{algorDetail.dataset_name}}-{{algorDetail.dataset_version}}</li>
          <li class="item container">CPU: {{workbenchDetail.container_resource_json.cpu}} / 核</li>
          <li class="item container">GPU: {{workbenchDetail.container_resource_json.gpu}} / 张</li>
          <li class="item container">MEMORY: {{workbenchDetail.container_resource_json.memory}} / G</li>
        </ul> -->
        <!-- 工作台目录 -->
        <!-- <ul class="work_config" v-if="workbenchDetail.framework_id">
          <li class="item">工作台内数据集目录<span class="gray">{{workbenchDetail.container_dataset_path}}</span>
            <el-tooltip placement="right" effect="dark">
              <div slot="content">默认数据集路径 /nfs/xxx <br />工作台内数据集目录为 /notebook/dataset/xxx</div>
              <i class="el-icon-info"></i>
            </el-tooltip>
          </li>
          <li class="item">工作台内代码目录<span class="gray">{{workbenchDetail.container_code_path}}</span>
            <el-tooltip placement="right" effect="dark">
              <div slot="content">工作台内的默认代码目录为 /notebook/code,<br />如果需要在工作台内显示训练结果,请修改算法内的输出目录为 /notebook/code</div>
              <i class="el-icon-info"></i>
            </el-tooltip>
          </li>
          <li class="item">输出结果目录<span class="gray">{{workbenchDetail.container_result_path}}</span>
            <el-tooltip placement="right" effect="dark">
              <div slot="content">算法的默认输出目录为 /notebook/result,<br />请勿修改默认输出目录，否则会导致tensorboard无法获取训练结果</div>
              <i class="el-icon-info"></i>
            </el-tooltip>
          </li>
        </ul> -->
        <div class="left_box">
          <div class="tips">基本信息</div>
          <el-row :gutter="24">
            <el-col :span="8">
              <div class="grid-content">
                <p class="label">服务名称</p>
                <span class="text">{{algorDetail.name}}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="grid-content">
                <p class="label">AI框架</p>
                <span class="text">{{algorDetail.framework_name}}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="grid-content">
                <p class="label">创建时间</p>
                <span class="text">{{algorDetail.created_at | unix_date}}</span>
              </div>
            </el-col>
          </el-row>
          <el-row :gutter="24">
            <el-col :span="8">
              <div class="grid-content">
                <p class="label">数据集目录</p>
                <span class="text dir">{{workbenchDetail.container_dataset_path}}</span>
                <el-tooltip :content="workbenchDetail.container_dataset_path" v-if="workbenchDetail.container_dataset_path">
                  <div slot="content">工作台内的默认代码目录为 /notebook/code,<br />如果需要在工作台内显示训练结果,请修改算法内的输出目录为 /notebook/code</div>
                  <i class="el-icon-info"></i>
                </el-tooltip>

              </div>
            </el-col>
            <el-col :span="8">
              <div class="grid-content">
                <p class="label">代码目录</p>
                <span class="text dir">{{workbenchDetail.container_code_path}}</span>
                <el-tooltip :content="workbenchDetail.container_code_path" v-if="workbenchDetail.container_code_path">
                  <div slot="content">默认数据集路径 /nfs/xxx <br />工作台内数据集目录为 /notebook/dataset/xxx</div>
                  <i class="el-icon-info"></i>
                </el-tooltip>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="grid-content">
                <p class="label">输出结果目录</p>
                <span class="text dir">{{workbenchDetail.container_result_path}}</span>
                <el-tooltip :content="workbenchDetail.container_result_path" v-if="workbenchDetail.container_result_path">
                  <div slot="content">算法的默认输出目录为 /notebook/result,<br />请勿修改默认输出目录，否则会导致tensorboard无法获取训练结果</div>
                  <i class="el-icon-info"></i>
                </el-tooltip>
              </div>
            </el-col>
          </el-row>
          <el-row :gutter="24">
            <el-col :span="24">
              <div class="grid-content">
                <p class="label">资源</p>
                <ul class="select_list" v-if="workbenchDetail.container_resource_json && workbenchDetail.container_resource_json.cpu">
                  <li class="item config">CPU: {{ workbenchDetail.container_resource_json && workbenchDetail.container_resource_json.cpu }} 核</li>
                  <li class="item config">GPU: {{ workbenchDetail.container_resource_json && workbenchDetail.container_resource_json.gpu }} 张</li>
                  <li class="item config">MEMORY: {{ workbenchDetail.container_resource_json && workbenchDetail.container_resource_json.memory }} G</li>
                </ul>
              </div>
            </el-col>
          </el-row>
        </div>
        <!-- 发布算法 -->
        <ul class="button_list" v-if="type === 'notebook'">
          <li class="item user_algor" @click="openUserVersion" v-permission:AlgorithmList="'algorithmProject.manage'">
            <i class="newiconfont icon-plane"></i>发布算法
          </li>
        </ul>
      </div>

    </div>

    <!-- 已发布算法列表 -->
    <div class="table_wrapper" v-if="type === 'notebook'">
      <div class="heads">
        <p>已发布算法列表</p>
        <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索版本号" class="search" size="small" />
      </div>
      <el-table :data="versionsData" :empty-text="emptyText" class="train-table">
        <el-table-column prop="name" label="算法版本">
        </el-table-column>
        <el-table-column prop="description" label="简介">
        </el-table-column>
        <el-table-column prop="created_at" :formatter="dateFormat" label="创建时间" sortable>
        </el-table-column>
        <el-table-column prop="username" label="创建人">
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template slot-scope="scope">
            <el-button size="mini" type="primary" icon="el-icon-download" v-permission:AlgorithmList="'workbench.manage'" @click="download(scope.row.id)">下载</el-button>
            <el-button size="mini" type="danger" icon="el-icon-delete" v-permission:AlgorithmList="'workbench.manage'" @click="deleteAlogrVersionConfirm(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    <!-- 分页器 -->
    <div class="pagination" v-show="algorithmTotal">
      <el-pagination background layout="total, prev, pager, next" :page-size="pageSize" :total="algorithmTotal" :currentPage="curPage" @current-change="handleCurrentChange">
      </el-pagination>
    </div>
    <div class="code_str" v-if="type === 'task'">
      <div class="heads">
        <p>代码结构</p>
        <el-input v-model="search" @change="reset" @keyup.enter.native="searchData" maxlength="45" clearable prefix-icon="el-icon-search" placeholder="搜索文件" class="search" size="small" />
      </div>
      <div class="code_contain">
        <div class="dir_tree">
          <el-tree :data="tree" :props="defaultProps" @node-click="handleNodeClick"></el-tree>
        </div>
        <div class="files">
          <div class="scroll_content">
            <!--打开编辑器使用 :isCanClick="true" -->
            <FileImage v-for="i in urlList" src="" :tip="i" :key="i" :preView="false" @clickImage="gotoEditor"/>
          </div>

        </div>
      </div>

    </div>
    <!-- workbench dialogs -->
    <create-workbench v-if="type === 'notebook'" ref="workbenchDialog" :editType="editType" :configData="workPopupData" :editData="resourceData" @close="closeWorkbenchConfig" @create="createWorkbenchConfig" @edit="updateResourceConfig">
    </create-workbench>
    <!-- version dialogs -->
    <user-version ref="userVersionDialog" :defaultVersionName="defaultVersionName" @close="closerVersion" @edit="userAlogrVersion">
    </user-version>
    <!-- dialogs -->
    <create-train ref="trainDialog" :configData="trainPopupData" @close="closerTrain" @create="checkCreateTrainFlow">
    </create-train>
  </div>
</template>

<script src="./index.js"></script>

<style lang="scss">
@import './index.scss';
</style>
