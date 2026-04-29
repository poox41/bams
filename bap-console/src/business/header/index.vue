<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liuhongbin
 * @Date: 2021-09-24 10:46:21
 * @LastEditors: Tentel
 * @LastEditTime: 2022-05-07 10:20:12
-->
<template>
  <div class="app-header-container" :style="{ ...calcHeaderStyle }">
    <div class="header-logo">
      <img :src="autoStyle.logo" :style="{ ...calcLogo }" />
    </div>
    <!-- 平台 -->
    <div class="nav_item_platform">
      <p
        :class="{ isActive: currentChild === 'dap' }"
        @click="changePlatform('dap')"
      >
        质量缺陷识别平台
      </p>
      <!-- 后续名字根据情况替换 -->
      <p
        :class="{ isActive: currentChild === 'analysis' }"
        @click="changePlatform('analysis')"
      >
        质量缺陷分析平台
      </p>
      <p
        :class="{ isActive: currentChild === 'trace' }"
        @click="changePlatform('trace')"
      >
        质量缺陷追溯平台
      </p>
    </div>
    <div class="header-user">
      <!-- 租户/项目组 dap用-->
      <el-cascader
        v-if="currentChild === 'dap'"
        v-model="spaceName"
        class="space-select"
        :options="spacesList"
        :props="setting"
        @change="handleSpace"
      ></el-cascader>
      <!-- 租户 其他子系统使用 -->
      <el-select
        v-if="currentChild !== 'dap'"
        v-model="spaceName[0]"
        class="space-select space-select-align"
        placeholder="请选择"
        @change="handleSpaceAlign"
      >
        <el-option
          v-for="item in spacesList"
          :key="item.id"
          :label="item.short_name"
          :value="item.id"
        >
        </el-option>
      </el-select>
      <el-dropdown
        class="space-dropdown"
        trigger="click"
        placement="bottom"
        @command="handleCommand"
      >
        <span class="el-dropdown-link">
          <span class="userName"
            >{{ userName }}<i class="el-icon-arrow-down el-icon--right"></i
          ></span>
        </span>
        <el-dropdown-menu slot="dropdown">
          <el-dropdown-item command="exit">退出</el-dropdown-item>
        </el-dropdown-menu>
      </el-dropdown>
    </div>
  </div>
</template>

<script>
import { mapGetters, mapMutations } from "vuex";
import { _localStorage } from "../../plugins/storage";
import { logout } from "@/api/user";
export default {
  name: "Header",
  props: {
    // spaces: { type: Array, default: () => [] },
    // space: { type: Object, default: () => ({}) },
    // tenant: { type: Object, default: () => ({}) }
  },
  data() {
    return {
      spaceName: [],
      isActive: "",
      title: "发电装备质量智能分析平台",
      userName: "",
      setting: {
        expandTrigger: "hover",
        value: "id",
        label: "short_name",
        children: "spaces",
      },
    };
  },
  computed: {
    ...mapGetters("user", [
      "autoStyle",
      "username",
      "currentChild",
      "spaces",
      "space",
      "tenant",
    ]),
    // todo: 后续可根据实际情况去除，目前为自定义样式保留
    calcHeaderStyle() {
      let headStyle = { "--header-bg-color": this.autoStyle.header_color };
      if (this.autoStyle.platform_name === "DaoCloud AI Platform") {
        headStyle = {
          ...headStyle,
          padding: "0 0 20px 0",
        };
      }
      return headStyle;
    },
    // todo: 后续可根据实际情况去除，目前为自定义样式保留
    calcLogo() {
      let logoStyle = {};
      if (this.autoStyle.platform_name === "DaoCloud AI Platform") {
        logoStyle = {
          height: "40px",
          marginTop: "-4px",
          marginRight: "10px",
        };
      }
      return logoStyle;
    },
    spacesList() {
      return this.spaces;
    },
  },

  watch: {
    username: {
      immediate: true,
      handler(str) {
        this.userName = str;
      },
    },
    tenant: {
      immediate: true,
      handler(str) {
        this.spaceName = [str.id, this.space.id];
      },
    },
    space: {
      immediate: true,
      handler(str) {
        this.spaceName = [this.tenant.id, str.id];
      },
    },
  },
  mounted() {
    this.spaceName = [this.tenant.id, this.space.id];
  },
  methods: {
    ...mapMutations("user", ["setSpace", "setTenant", "setCurrentChild"]),
    // 切换租户/项目组
    handleSpace(name) {
      const curTenant = this.spacesList.find((item) => item.id === name[0]);
      const command = curTenant.spaces.find((item) => item.id === name[1]);
      this.setTenant(curTenant);
      _localStorage.tenant = curTenant;
      this.setSpace(command);
      _localStorage.space = command;
      window.wex.mapMutations.setSpaceEvent({
        space: command,
        tenant: curTenant,
      });
    },
    // todo: 后续可根据实际情况去除，目前为其他两个子应用过渡使用
    // 切换租户/项目组 非 dap使用
    handleSpaceAlign(name) {
      const curTenant = this.spacesList.find((item) => item.id === name);
      const command = curTenant.spaces[0];
      this.setTenant(curTenant);
      _localStorage.tenant = curTenant;
      this.setSpace(command);
      _localStorage.space = command;
      window.wex.mapMutations.setSpaceEvent({
        space: command,
        tenant: curTenant,
      });
    },
    async handleCommand(command) {
      if (command === "exit") {
        // keycloak login  need fetch logout api
        if (_localStorage.keycloakcode) {
          const data = { refresh_token: _localStorage.refresh_token };
          await logout(data);
        }
        window.localStorage.clear();
        window.history.pushState({}, "登录", "/console-login");
      }
    },
    changePlatform(name) {
      this.setCurrentChild(name);
      window.history.pushState({}, "", `/${name}`);
    },
  },
};
</script>

<style lang="scss" scoped>
.app-header-container {
  width: 100vw;
  height: 40px;
  display: flex;
  align-items: center;
  // justify-content: space-between;
  padding: 0 20px;
  box-sizing: border-box;
  background-color: var(--header-bg-color);
  .header-logo {
    width: 25%;
    height: 40px;
    img {
      height: 24px;
      margin-top: 8px;
      margin-right: 13px;
      background-repeat: no-repeat;
      background-size: contain;
      background-position: center;
    }
  }
  .nav_item_platform {
    width: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: rgb(178, 175, 175);
    font-size: 16px;
    p {
      cursor: pointer;
      margin-right: 20px;
    }
    .isActive {
      color: #fff;
    }
  }
  .header-user {
    width: 25%;
    text-align: right;
    .userName {
      font-size: 14px;
      color: #ccd1d9;
      border-left: 1px solid #595f69;
      padding-left: 10px;
      overflow: hidden;
    }
    .space-select {
      margin-right: 10px;
      margin-left: 10px;
    }
    /deep/ .space-select .el-input--suffix .el-input__inner {
      padding-right: 10px;
      padding-left: 10px;
      height: 26px;
      line-height: 26px;
      background: #1e263e;
      color: #ccd1d9;
      border: 1px solid #1e263e;
    }
    /deep/ .space-select .el-input__inner {
      width: 200px;
    }
    /deep/ .space-select-align .el-input .el-select__caret {
      height: 26px;
      line-height: 26px;
    }
  }
}
</style>
