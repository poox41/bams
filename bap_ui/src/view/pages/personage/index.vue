<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-24 14:43:55
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-05-13 10:07:06
-->
<template>
  <div class="personage_box">
    <div class="title">个人信息</div>
    <div class="list_box">
      <ul>
        <li class="item"><span class="type">用户名</span>{{curUserInfo.username}}</li>
        <li class="item"><span class="type">管理组</span>{{curUserInfo.platform_role}}</li>
        <li class="item"><span class="type">租户</span>
          <el-cascader size="small" v-model="spaceName" popper-class="tenantSelect" :options="spaces" :props="setting"></el-cascader>
        </li>
        <li class="item"><span class="type">邮箱</span>{{curUserInfo.email}}</li>
        <!-- <li class="item"><span class="type">手机号</span>{{curUserInfo.phone_number}}</li> -->
        <li class="item"><span class="type">创建时间</span>{{curUserInfo.created_at | unix_date}}</li>
      </ul>
      <div class="operation_box">
        <el-button size="mini" type="primary" icon="el-icon-edit" @click="openPasswordDialog">修改密码</el-button>
      </div>
    </div>
    <!-- password dialogs -->
    <update-password ref="passwordDialog" @updatePassword="updatePassword">
    </update-password>
  </div>
</template>

<script src='./index.js'></script>

<style lang="scss">
@import './index.scss';
</style>
