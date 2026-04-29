<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-29 15:59:09
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-21 11:14:26
-->
<template>
  <div class="dataset_list_box">
    <div class="head-form">
      <!-- 标题栏 -->
      <div class="title_box">
        <div class="text">{{info.name}}</div>
      </div>

      <el-button size="small" @click="deleteConfirm(info)" v-permission:DatasetList="'dataset.manage'">删除版本</el-button>
      <el-button size="small" type="primary" @click="download" v-permission:DatasetList="'dataset.query'">下载标注文档</el-button>
    </div>
    <section class="baseInfo">
      <h3>基本信息</h3>
      <div class="grid_content">
        <div v-for="(item,i) in form" :key="i" :class="{longLabel:i === 'id'}">
          <p>{{item}}</p>
          <el-tooltip :disabled="i !== 'description'" effect="dark" :content="info[i] ? info[i].toString() : '0'" placement="top-start">
            <span v-if="i === 'data_type'">{{info[i] | data_type_filter}}</span>
            <span v-else-if="i === 'annotation_type'">{{info[i] | dataset_type}}</span>
            <span v-else-if="i === 'label_format'">{{info[i] | label_format_filter}}</span>
            <span v-else>{{info[i]}}</span>
          </el-tooltip>
        </div>
      </div>
    </section>
    <section>
      <h3>标注对象</h3>
      <div class="img_list">
        <div v-for="(item,i) in info.dataset_file_list" :key="i">
          <FileImage :src="`${baseUrl}${item.thumbnail_url}`" :tip="item.file_name" :urlList="info.dataset_file_list" />
        </div>
      </div>
    </section>
    <section>
      <h3>标注文档</h3>
      <div class="img_list">
        <div v-for="(item,i) in info.label_file_list" :key="i">
          <!-- <div class="file"></div> -->
          <!-- <el-image :src="`${baseUrl}${item.thumbnail_url}`" lazy class="el_image" />
          <el-tooltip effect="dark" :content="item.file_name" placement="top-start">
            <span class="img_name">{{item.file_name}}</span>
          </el-tooltip> -->
          <FileImage :src="`${baseUrl}${item.thumbnail_url}`" :tip="item.file_name" :urlList="info.label_file_list" :preView="false" />
        </div>
      </div>
    </section>
  </div>
</template>
<script src='./index.js'></script>
<style lang="scss">
@import './index.scss';
</style>
