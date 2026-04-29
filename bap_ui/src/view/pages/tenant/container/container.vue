<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-09 15:07:39
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-04-28 16:13:13
-->
<template>
  <el-container class="app-content">
    <el-header class="app-header-container" v-if="isShowHeader">
      <dx-header :userInfo="userInfo" :space="space" :spaces="spaces" :tenant="tenant" @updateMenu="updateMenu">
      </dx-header>
    </el-header>
    <el-container class="app-content-container">
      <!-- <el-aside class="app-aside" v-show="!error_info"> -->
      <dx-aside ref="aside" :spaces="spaces"></dx-aside>
      <!-- </el-aside> -->
      <el-container class="app-main-container">
        <el-main class="app-main">
          <dx-breadcrumb />
          <div class="app-main-content">
            <router-view />
            <el-footer class="app-footer-container">
              <!-- <dx-footer>
              </dx-footer> -->
            </el-footer>
          </div>
        </el-main>

      </el-container>
    </el-container>
  </el-container>
</template>

<script src="./container.js"></script>

<style lang="scss">
.app-content {
  width: 100%;
  height: 100%;
  .app-header-container {
    width: 100%;
    height: 40px !important;
    // background-color: #040D29;
    box-shadow: 0 2px 4px 0 rgba(214, 214, 214, 0.5);
    padding: 0;
  }
  .app-content-container {
    display: flex;
    background-color: #f5f6fa;
    overflow: hidden;
    .app-aside {
      // max-width: 200px !important;
      // width: 200px !important;
      height: 100%;
      background-color: #363f46;
      overflow-y: auto;
      overflow-x: hidden;
    }
    .app-main-container {
      // flex: 1;
      height: 100%;
      display: flex;
      flex-direction: column;
      background: #f1f3f6;
      position: relative;
      // overflow: auto;
      .app-main {
        height: calc(100% - 40px);
        overflow: hidden;
        padding: 20px 0 !important;
      }
      .app-main-content {
        height: 100%;
        padding: 0 20px;
        overflow: auto !important;
      }
    }
    .app-footer-container {
      width: 100%;
      height: 40px !important;
      line-height: 40px;
      background-color: transparent;
    }
  }
}
</style>
