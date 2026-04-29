<!--
 * @Description:
 * @Version: 2.0
 * @Autor: jingxinhang
 * @Date: 2022-02-21 10:32:56
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-28 16:11:50
-->
<template>
  <div class="welcome">
    <div class="content">
      <div class="username">
        Hi，{{userInfo.username}} 欢迎使用！
      </div>
      <div class="tips">
        <div class="info">
          <i class="newiconfont" :class="currentInfo.icon"></i>
          <p>{{currentInfo.text}}</p>
          <span class="err">{{currentInfo.tips}}</span>
          <!-- <el-button type="success" size="mini" v-if="currentInfo.btn">前往绑定</el-button> -->
        </div>

      </div>
    </div>

  </div>

</template>

<script src='./index.js'></script>

<style lang="scss">
@import './index.scss';
</style>
