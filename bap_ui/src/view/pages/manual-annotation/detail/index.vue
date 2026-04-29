<!--
 * @Description: 数据标注
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-16 10:32:36
 * @LastEditors: liyumeng
 * @LastEditTime: 2021-12-22 14:21:32
-->
<template>
  <div class="manual-annotation-detail">
    <!-- <i class="el-icon-back back-icon" @click="back">&nbsp;返回</i> -->
    <div class="detail-container">
      <div class="annotation-content" :style="{'width': `${maxWidth}px`}">
        <div class="annotation-check-box">
          <div class="annotation-operate">
            <el-button type="primary" size="mini" @click="checkHandler('up')">上一张</el-button>
            <p class="annotation-operate-number">{{ currentIndex }} /&nbsp;{{ annotationInfo.total }}</p>
            <p class="annotation-operate-skip">跳转到&nbsp;&nbsp;<input class="input-skip" v-model="skipNumber" @keyup="replaceSkipNumber($event)">&nbsp;&nbsp;张</p>
            <el-button type="primary" size="mini" @click="checkHandler('down')">下一张</el-button>
          </div>
          <el-radio-group class="oper-btn" v-model="isPolygon" @change="jumpHint">
            <el-radio label="polygon">多边形</el-radio>
            <el-radio label="rectangle">矩形</el-radio>
          </el-radio-group>
        </div>
        <div class="annotation-canvas-container" v-loading="canvasLoading" element-loading-background="rgba(0, 0, 0, 0.3)">
          <div class="annotation-canvas" :style="{'width': `${maxWidth}px`,'height': `${maxHeight}px`}">
            <!-- 画板 -->
            <canvas id="canvas" width="0" height="0"></canvas>
          </div>
        </div>
      </div>
      <div class="annotation-label" :style="{width: `calc(100% - ${maxWidth}px)`}">
        <div class="annotation-title">
          <p class="content-search-label">标签栏</p>
          <div class="operate-btn">
            <el-button type="primary" size="mini" @click="createLabel">添加标签</el-button>
            <el-button type="danger" size="mini" @click="deleteLabel">删除标签</el-button>
          </div>
        </div>
        <div class="content-tags-search">
          <el-input placeholder="请输入标签名称" prefix-icon="el-icon-search" v-model="tagValue" @input="searchTag" size="small"></el-input>
          <div class="label-list-container" v-loading="tagsLoading">
            <div class="list-container-scroll">
              <div class="label-list-item" v-for="item in annotationLabelListShow" :key="item.name">
                <div class="list-item-top">
                  <p class="label-name">
                    <el-radio :label="item" v-model="labelChecked" @change="changeLabelSelected(item)"></el-radio>
                    <span class="label-tag-name">{{item.name}}</span>
                  </p>
                  <p class="label-expend" @click="operateExpend(item)">标注记录&nbsp;<i :class="item.expend ? 'el-icon-arrow-down' : 'el-icon-arrow-right'"></i></p>
                </div>
                <div class="label-annotation-content" v-show="item.expend">
                  <ul class="annotation-content-list" v-if="item.tag_info.shapes.length">
                    <li class="item" v-for="(tagitem, index) in item.tag_info.shapes" :key="index" :title="tagitem.points">
                      <span class="del" @click="deletePoint(index,item.tag_info.shapes)">x</span>
                      {{index+1}}:&nbsp;&nbsp;{{tagitem.points}}
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <!-- 新建标签 -->
    <CreateLabel ref="labelDialog" :picId="pictureId" :annotationId="annotationId" @toGetTaskTagsList="getPicAnnotation"></CreateLabel>
    <!-- 删除标签 -->
    <DeleteLabel ref="labelDelete" :tagsList="annotationLabelList" :annotationId="annotationId" @toGetTaskTagsList="getPicAnnotation"></DeleteLabel>
  </div>
</template>
<script src='./index.js'></script>
<style lang="scss" scoped>
.manual-annotation-detail {
  .back-icon {
    cursor: pointer;
    color: #3d444f;
    margin-bottom: 10px;
  }
  .detail-container {
    display: flex;
    background-color: #fff;
    .annotation-content {
      // width: 880px;
      padding: 20px 0px 0 0;
      border-right: 1px solid #e4e7ed;
      box-sizing: border-box;
      .annotation-check-box {
        display: flex;
        align-items: center;
        margin: 0 20px 10px 0px;
        .annotation-operate {
          display: flex;
          justify-content: center;
          align-items: center;
          transform: translateX(10%);
          width: calc(100% - 190px);
        }
        .oper-btn {
          width: 190px;
          text-align: right;
        }
        .annotation-operate-number {
          margin: 0px 5px 0 10px;
          font-size: 14px;
        }
        .annotation-operate-skip {
          margin: 0px 10px 0 0;
        }
        .input-skip {
          width: 30px;
        }
      }

      .annotation-canvas-container {
        width: 100%;
        height: 100%;
      }
      .annotation-canvas {
        // width: 880px;
        // height: 600px;
        // line-height: 600px;
        // text-align: center;
        display: flex;
        justify-content: center;
        align-items: center;
        background-color: #3c3838;
        position: relative;
        // float: left;
        canvas {
          // transform: translateY(50%);
          // margin-top: -50%;
        }
      }
    }
    .annotation-label {
      // width: calc(100% - 880px);
      padding: 20px 0 0 0;
    }
    .annotation-title {
      padding: 0 20px 10px 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid #e4e7ed;
    }
    .content-tags-search {
      padding: 10px 20px 20px 20px;
    }
    .label-list-container {
      height: calc(100vh - 265px);
      overflow: hidden;
      padding-top: 15px;
      .list-container-scroll {
        height: 100%;
        overflow: scroll;
      }
    }
    // 手风琴
    .label-list-item {
      width: calc(100% -2px);
      border: 1px solid #e4e7ed;
      border-radius: 3px;
      margin-bottom: 5px;
      .list-item-top {
        height: 36px;
        display: flex;
        padding: 0 5px;
        align-items: center;
        justify-content: space-between;
        .label-name {
          display: flex;
          align-items: center;
          margin-right: 5px;
          font-size: 14px;
          width: calc(100% - 80px);
          /deep/ .el-radio__label {
            display: none;
          }
          .label-tag-name {
            width: calc(100% - 10px);
            margin-left: 10px;
            color: #606266;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
          }
        }
        .label-checked {
          margin-right: 5px;
        }
        .label-expend {
          width: 70px;
          font-size: 13px;
          user-select: none;
          color: #656a72;
          cursor: pointer;
        }
      }
      .label-annotation-content {
        padding: 15px;
        .annotation-content-list {
          margin-top: 10px;
          font-size: 14px;
          line-height: 26px;
          color: #272727;
          overflow: hidden;
          .item {
            width: 100%;
            padding: 0;
            box-sizing: border-box;
            text-overflow: ellipsis;
            white-space: nowrap;
            overflow: hidden;
          }
          .item:hover {
            background-color: #eff4ff;
          }
          .del {
            display: inline-block;
            width: 16px;
            color: #ef4646;
            text-align: center;
            cursor: pointer;
          }
        }
      }
    }
  }
}
</style>
