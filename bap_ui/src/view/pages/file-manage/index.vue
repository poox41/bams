<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-03-08 11:50:36
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-05-17 11:08:52
-->
<template>
  <div class="file-manage-container">
    <div class="top">
      <div class="title">文件管理</div>
    </div>
    <div class="bottom">
      <div slot="content" class="content">
        <iframe
          ref="fileManager"
          :src="tensorboardUrl"
          width="100%"
          height="550px">
        </iframe>
      </div>
    </div>
  </div>
</template>

<script src="./index.js"></script>

<style lang="scss">
@import './index.scss';
</style>
