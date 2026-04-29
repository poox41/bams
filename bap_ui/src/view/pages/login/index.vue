<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-11-09 15:07:39
 * @LastEditors: jingxinhang
 * @LastEditTime: 2022-02-15 09:55:22
-->
<template>
  <div class="login_max_container">
    <div class="left_box">
      <div class="left_container">
        <div class="login_picture"></div>
        <!-- <div class="login_slogan">
          <div class="title">{{sloganTitle}}</div>
          <div class="second">{{sloganSecond}}</div>
        </div> -->
      </div>
    </div>
    <div class="right_box">
      <div class="right_container">
        <div class="logo_pic">
          <img :src="autoStyle.loginLogo" :style="{...calcLogoStyle}">
          <div class="company_name" :style="{...calcCompanyStyle}">{{autoStyle.platform_name}}</div>
        </div>
        <div class="input_box">
          <el-form
            :model="form"
            :rules="rules"
            label-width="100px"
            ref="form"
            label-position="top"
            @submit.native.prevent>
            <!-- 账号名称 -->
            <el-form-item label="用户名" prop="username">
              <el-input
                class="input_user"
                v-model="form.username"
                placeholder="请输入用户名">
              </el-input>
            </el-form-item>
            <!-- 密码 -->
            <el-form-item label="密码" prop="password">
              <el-input
                class="input_user"
                type="password"
                v-model="form.password"
                @keyup.enter.native="onSubmit()"
                placeholder="请输入密码">
              </el-input>
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                class="login_btn"
                @click="onSubmit()">登 录</el-button>
            </el-form-item>
          </el-form>
        </div>
      </div>
      <!-- <div class="copyright">&copy; Daocloud · 2019</div> -->
    </div>
    <dx-lotus-loading v-if="loadingStatus"></dx-lotus-loading>
  </div>
</template>

<script src="./index.js"></script>

<style lang="scss">
@import './index.scss';
</style>
