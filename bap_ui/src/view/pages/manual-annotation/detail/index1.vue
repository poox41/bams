<template>
  <div class="manual-annotation-container">
    <div class="top_attribute_box">
      <div class="progress">
        <el-progress :text-inside="true" :stroke-width="20" :percentage="getPercentage"></el-progress>
      </div>
      <div class="number_box">
        <p class="current">{{ currentIndex }} /&nbsp;</p>
        <p class="total">{{ annotationInfo.total }}</p>
      </div>
      <div class="skip_box">
        跳转到
        <input class="input_skip" v-model="skipNumber" @keyup="replaceSkipNumber($event)">
        张
      </div>
      <div class="skip_box">识别准确率: {{averageAccuracy}}%</div>
      <!-- <div class="check_box">
        <el-checkbox v-model="checked">标注弹窗</el-checkbox>
      </div> -->
      <div class="check_box">
        <el-checkbox v-model="isPolygon" @change="jumpHint">多边形</el-checkbox>
      </div>
      <div class="project_info" @click="openProjectInfo">项目信息</div>
      <div class="collect_box" @click="switchAnnotationWorkflow">
        <span class="name" v-show="collectStatus">退出收藏夹</span>
        <span class="name" v-show="!collectStatus">收藏夹</span>
        (<span class="red">{{collectPicList.length}}</span>)</div>
      <div class="project_popup" v-show="projectInfoStatus">
        <div class="address">
          <div class="path">
            <p class="title">项目名称:</p>
            <input class="url yellow" type="text" v-model="annotationInfo.name" readonly="readonly" />
          </div>
          <div class="path">
            <p class="title">数据来源地址:</p>
            <input class="url pink" type="text" v-model="annotationInfo.source_path" readonly="readonly" />
          </div>
          <div class="path">
            <p class="title">标注输出地址:</p>
            <input class="url blue" type="text" v-model="annotationInfo.destination_path" readonly="readonly" />
          </div>
        </div>
      </div>
      <div class="release_box" @click="switchDataSetPopup">发布数据集</div>
    </div>
    <div class="content_box">
      <!-- 画板 -->
      <div class="center_canvas_box">
        <div class="top_right" @click="switchCollectStatus">
          <i class="iconfont icon-shoucang" v-if="imgData.collected === 'True'"></i>
          <i class="iconfont icon-weishoucang" v-else></i>
        </div>
        <canvas id="canvas" width="0" height="0"></canvas>
      </div>
      <!-- 标注块 -->
      <div class="left_position_box">
        <div class="record_box">
          <p class="title">标注记录</p>
          <ul class="position_list">
            <li
              class="item"
              v-for="(item, index) in points"
              :key="index"
              :title="item.shapes.points">
              <span class="del" @click="deletePoint(index)">x</span>
              {{index+1}}:&nbsp;&nbsp;{{item.shapes.points}}
            </li>
          </ul>
        </div>
        <div class="button_box">
          <div class="button_base next_button" @click="recognitionContent">识别内容</div>
        </div>
      </div>
    </div>
    <!-- 识别内容列表 -->
    <div class="recognition_result" v-if="points.length > 0">
      <div class="title">识别内容列表:</div>
      <div class="result_list">
        <el-form>
          <el-form-item v-for="(item, index) in points"
          :key="index"
          :title="item.shapes.label"
          :label="getReSultNumber(index)"
          label-width="40px">
            <el-input
              v-model="item.shapes.label">
            </el-input>
          </el-form-item>
        </el-form>
      </div>
    </div>
    <!-- 操作按钮 -->
    <div class="handle_box">
      <div class="button_base previous_button" @click="checkHandler('up')">上一张</div>
      <div class="button_base next_button" @click="checkHandler('down')">下一张</div>
    </div>
    <!-- 新建数据集弹层 -->
    <el-dialog
      class="create_dataset_layer"
      :close-on-click-modal="false"
      title="发布数据集"
      width="520px"
      :visible.sync="datasetStatus"
      :before-close="switchDataSetPopup">
    <!-- content -->
    <el-form
      :model="form"
      :rules="rules"
      label-width="100px"
      ref="form"
      @submit.native.prevent>
      <el-form-item
        label="数据集名称"
        prop="name">
        <el-input
          v-model="form.name"
          auto-complete="off"
          size="small">
        </el-input>
      </el-form-item>
      <el-form-item label="数据集简介">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="5">
        </el-input>
      </el-form-item>
    </el-form>
    <!-- 按钮 -->
    <span slot="footer" class="dialog-footer">
      <el-button size="mini" @click="switchDataSetPopup">取 消</el-button>
      <el-button size="mini" type="primary" @click="createDataset">确 定</el-button>
    </span>
    </el-dialog>
  </div>
</template>

<script src='./index.js'></script>

<style lang="scss" scoped>
.create_dataset_box{
  .el-form-item{
    margin-bottom: 0 !important;
  }
}

@import './index.scss';
</style>
