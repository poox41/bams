<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2022-04-14 17:56:36
 * @LastEditors: Tentel
 * @LastEditTime: 2022-05-07 14:44:57
-->
<template>
  <div class="console_login_container">
    <!-- <div class="left_box">
      <div class="left_container">
        <div class="login_picture"></div>
      </div>
    </div> -->
    <div class="console_login_header">
      <img src="../../assets/images/login-logo-text.png" alt="" />
      <span class="line"></span>
      <span class="text">发电装备质量智能分析平台</span>
    </div>
    <div class="right_box">
      <div class="right_container">
        <div class="title">{{ isBingding ? "用户绑定" : "平台登录" }}</div>
        <div class="input_box">
          <el-form
            ref="form"
            :model="form"
            :rules="rules"
            hide-required-asterisk
            label-width="100px"
            label-position="top"
            @submit.native.prevent
          >
            <!-- 账号名称 -->
            <el-form-item label="用户名" prop="username">
              <el-input
                v-model="form.username"
                class="input_user"
                placeholder="请输入用户名"
              >
              </el-input>
            </el-form-item>
            <!-- 密码 -->
            <el-form-item label="密码" prop="password">
              <el-input
                v-model="form.password"
                class="input_user"
                :type="showPsw ? 'text' : 'password'"
                placeholder="请输入密码"
                @keyup.enter.native="onSubmit()"
              >
                <i
                  slot="suffix"
                  :class="[
                    showPsw ? 'iconfont icon-eye' : 'iconfont icon-eye-slash',
                  ]"
                  style="margin-top: 8px; font-size: 16px; color: #3d444f"
                  autocomplete="auto"
                  @click="showPsw = !showPsw"
                />
              </el-input>
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                class="login_btn"
                :loading="loadingStatus"
                @click="onSubmit()"
                >{{ isBingding ? "绑 定" : "登 录" }}</el-button
              >
            </el-form-item>
          </el-form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { _localStorage } from "../../plugins/storage";
import { mapMutations } from "vuex";
import {
  getUserInfo,
  getALlSpaces,
  login,
  getLoginMethods,
  getToken,
  bindUser,
} from "@/api/user";
import { first } from "lodash";
// import Vue from 'vue';
// import keycloak from "@dsb-norge/vue-keycloak-js";

// Vue.use(keycloak, {
//   init: {
//     onLoad: "login-required",
//   },
//   config: {
//     url: "http://10.70.12.11:38127/auth",
//     realm: "dap-dev",
//     clientId: "dap-server",
//   },
//   onReady: (keycloak) => {
//     //获取用户的信息
//     keycloak.loadUserProfile().success((data) => {
//       console.log(data);
//       console.log(Vue.prototype.$keycloak)
//     });
//   },
// });
export default {
  name: "Login",
  data() {
    return {
      form: {
        username: "",
        password: "",
      },
      loginLogoImage: require("../../assets/login/login-logo.png"), // eslint-disable-line
      platform_name: "发电装备质量智能分析平台",
      loadingStatus: false,
      sloganTitle: "DaoCloud AI Platform",
      rules: {
        username: [
          { required: true, message: "请输入用户名", trigger: "blur" },
          {
            pattern: /^[a-z0-9-_]+$/,
            message: "名称只能由小写字母、数字、- 和_组成",
          },
        ],
        password: [
          { required: true, message: "请输入用户密码", trigger: "blur" },
          {
            pattern: /^[a-zA-Z0-9]+$/,
            message: "密码只能由大小写字母、数字组成",
          },
        ],
      },
      showPsw: false, // 密码显示控制
      isBingding: false,
      userInfo: "", //绑定用户
    };
  },
  created() {
    // this.init()
    this.getLoginMethods();
  },
  mounted() {
    // this.getLoginMethods();
  },
  methods: {
    ...mapMutations("user", [
      "setUserInfo",
      "setSpaces",
      "setToken",
      "setTenant",
      "setSpace",
      "setOauthType",
    ]),
    onSubmit() {
      if (this.isBingding) {
        const data = {
          oauth_user_id: this.userInfo.userinfo.sub,
          oauth_type: this.userInfo.oauth_type,
          access_token: this.userInfo.access_token,
          ...this.form,
        };
        bindUser(data).then((res) => {
          this.getUserInfo();
          this.getALlSpaces();
        });
      } else {
        this.$refs.form.validate((valid) => {
          if (!valid) {
            return;
          }
          this.loadingStatus = true;
          const data = {
            ...this.form,
          };
          login(data).then((res) => {
            _localStorage.auth_token = res.token;
            this.setToken(res.token);
            this.getUserInfo();
            this.getALlSpaces();
          });
        });
      }
    },
    getLoginMethods() {
      const code = _localStorage.keycloakcode;
      if (_localStorage.auth_token) retrun;
      if (code) {
        const data = {
          code,
          redirect_uri: window.location.origin,
          oauth_type: "KeyCloak",
        };
        getToken(data).then((res) => {
          _localStorage.auth_token = res.access_token;
          _localStorage.oauth_type = res.oauth_type;
          _localStorage.refresh_token = res.refresh_token;
          this.setToken(res.access_token);
          this.setOauthType(res.oauth_type);
          if (res.userinfo) {
            this.userInfo = res;
            this.isBingding = true;
          } else {
            this.getUserInfo();
            this.getALlSpaces();
          }
        }).catch(()=>{
          _localStorage.removeItem('keycloakcode');
        })
      } else {
        getLoginMethods().then((res) => {
          if (res.type === "KeyCloak") {
            const { base_url, realms, client_id } = res;
            const url = `${base_url}/realms/${realms}/protocol/openid-connect/auth?client_id=${client_id}&response_type=code&scope=openid&redirect_uri=${window.location.origin}`;
            console.log(url);
            window.location.href = url;
          }
        });
      }
    },
    getUserInfo() {
      getUserInfo().then((res) => {
        console.log(res);
        _localStorage.userInfo = res;
        this.setUserInfo(res);
      });
    },
    // todo: 是否存在租户和项目的后续处理，需要自定义
    getALlSpaces() {
      getALlSpaces().then((res) => {
        const spacesList = res;
        const list = spacesList.filter(
          (item) => item.spaces && item.spaces.length
        );
        const tenant = first(list);
        const space = tenant ? first(tenant.spaces) : {};
        _localStorage.tenant = tenant;
        _localStorage.space = space;
        _localStorage.spaces = list;
        this.setSpaces(list);
        this.setSpace(space);
        this.setTenant(tenant);
        this.loadingStatus = false;
        window.history.pushState({}, "识别平台", "/dap");
      });
    },
  },
};
</script>

<style lang="scss" scoped>
.console_login_container {
  width: 100%;
  height: 100%;
  min-height: 580px;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: end;
  background: url("../../assets/images/login-back-bg.png") no-repeat center
    center fixed;
  background-size: cover;
  height: 100%;
  .console_login_header {
    display: flex;
    align-items: center;
    position: absolute;
    top: 48px;
    left: 48px;
    img {
      width: 122px;
      height: 24px;
    }
    .line {
      display: inline-block;
      width: 1px;
      height: 24px;
      background: #ffffff;
      margin: 0 20px;
    }
    .text {
      font-size: 18px;
      font-family: PingFangSC-Regular, PingFang SC;
      font-weight: 400;
      color: #ffffff;
      line-height: 25px;
    }
  }
  .left_box {
    width: 40%;
    height: 100%;
    background-color: #3540b4;
    position: absolute;
    top: 0;
    left: 0;
    z-index: 1;
    .left_container {
      width: 100%;
      position: relative;
      top: 50%;
      transform: translateY(-55%);
      overflow: hidden;
      .login_picture {
        width: 100%;
        height: 450px;
        background-image: url(../../assets/login/login.png);
        background-repeat: no-repeat;
        background-position: center;
        background-size: 450px 450px;
        overflow: hidden;
      }
      .login_slogan {
        width: 100%;
        padding: 0 50px;
        margin-top: 40px;
        text-align: center;
        overflow: hidden;
        box-sizing: border-box;
        .title {
          width: 100%;
          height: 34px;
          line-height: 34px;
          color: #fff;
          font-size: 24px;
          overflow: hidden;
        }
        .second {
          width: 100%;
          height: 24px;
          line-height: 24px;
          margin-top: 32px;
          color: #fff;
          font-size: 16px;
          overflow: hidden;
        }
      }
    }
  }
  .right_box {
    width: 440px;
    height: 480px;
    background: #ffffff;
    box-shadow: 0px 1px 2px 0px rgba(228, 231, 237, 0.5);
    border-radius: 6px;
    border: 1px solid #e4e7ed;
    overflow: hidden;
    z-index: 1;
    margin-right: 120px;
    .right_container {
      height: 100%;
      padding: 60px 40px 78px;
      .title {
        font-size: 24px;
        font-family: PingFangSC-Regular, PingFang SC;
        font-weight: 400;
        color: #1f2126;
        line-height: 30px;
      }
      // .company_name{
      //   width: 100%;
      //   height: 40px;
      //   line-height: 40px;
      //   margin-top: 10px;
      //   font-size: 24px;
      //   color: #02398F;
      //   text-align: center;
      //   overflow: hidden;
      // }
      .input_box {
        margin: 0 auto;
        padding-top: 60px;
        overflow: hidden;
        .el-form-item {
          margin-bottom: 22px;
          &:last-child {
            border: none;
          }
        }
        ::v-deep {
          .el-form-item__label {
            font-size: 14px;
            font-family: PingFangSC-Regular, PingFang SC;
            font-weight: 400;
            color: #3d444f;
            line-height: 14px;
          }
        }
        .input_user {
          height: 40px;
          line-height: 40px;
          .el-input__inner {
            border: 0;
            border-radius: 0;
            padding: 0 5px;
          }
        }
        .login_btn {
          width: 100%;
          margin-top: 20px;
          width: 360px;
          height: 40px;
          background: #18b073;
          border-radius: 4px;
        }
        .el-form-item:last-child {
          margin-bottom: 0;
        }
      }
    }
    .copyright {
      width: 100%;
      height: 24px;
      line-height: 24px;
      font-size: 14px;
      color: rgba($color: #000000, $alpha: 0.4);
      text-align: center;
      overflow: hidden;
      position: absolute;
      left: 0;
      bottom: 20px;
      z-index: 2;
    }
  }
}
</style>
