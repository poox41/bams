<template>
  <div class="version_info_container">
    <div class="title">版本信息</div>
    <div class="list_box">
      <ul>
        <li class="item" v-for="(item, index) in versionInfo" :key="index">
          <span class="type">{{item.name}}</span>{{item.ver}}
        </li>
      </ul>
    </div>
  </div>
</template>

<script src='./index.js'></script>

<style lang="scss">
@import './index.scss';
</style>
