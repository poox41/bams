<template>
  <div class="app-header clearfix" :style="{...calcHeaderStyle}">
    <ul class="header_list">
      <!-- 公司名 -->
      <li class="nav_item">
        <!-- @click="goItemPage('Homepage')" -->
        <div class="company_box">
          <!-- <img src="@/assets/img/new-logo.png"/> -->
          <img :src="autoStyle.logo" :style="{...calcLogo}" />
          <!-- <div class="title">{{title}}</div> -->
        </div>
      </li>
      <!-- 平台 -->
      <!-- <li class="nav_item_platform" v-if="autoStyle.show_child_system">
        <p class="">质量缺陷识别平台</p>
        <p class="">质量缺陷分析平台</p>
        <p class="">质量缺陷追溯平台</p>
      </li> -->
      <!-- 用户 -->
      <li class="nav_item">
        <div class="user_box">
          <!-- 只有管理员用户才能切换视图 -->
          <span v-if="userInfo.platform_role === 'platform_admin'" class="change-viewer" @click="changeViewer">{{isUserViewer ? '切换为管理员视图' : '切换为项目组视图'}}</span>
          <!-- 租户 -->
          <el-cascader v-if="isUserViewer" class="space-select" v-model="spaceName" :options="spacesList" :props="setting" @change="handleSpace"></el-cascader>
          <el-dropdown class="space-dropdown" trigger="click" placement="bottom" @command="handleCommand">
            <span class="el-dropdown-link">
              <span class="userName">{{ userInfo.username }}<i class="el-icon-arrow-down el-icon--right"></i></span>
            </span>
            <el-dropdown-menu slot="dropdown">
              <el-dropdown-item command="Document">开发者文档</el-dropdown-item>
              <el-dropdown-item command="Personage">个人信息</el-dropdown-item>
              <el-dropdown-item command="exit">退出</el-dropdown-item>
            </el-dropdown-menu>
          </el-dropdown>
        </div>
      </li>
      <!-- <li class="nav-item setting-icon" v-if="userInfo.platform_role === 'platform_admin'">
        <el-dropdown @command="handleCommand">
          <span class="el-dropdown-link">
            <svg><use xlink:href="#icon_setting"></use></svg>
          </span>
          <el-dropdown-menu class="right_box" slot="dropdown">
            <el-dropdown-item command="UserManage">用户管理</el-dropdown-item>
          </el-dropdown-menu>
        </el-dropdown>
      </li> -->
    </ul>
  </div>
</template>

<script>
// api
import { get } from 'vuex-pathify';
import AuthService from '@/services/auth.service';
import PermissionService from '@/services/permission.service';
import StorageService from '@/services/storage.service';
import store from '@/store/index';

export default {
  name: 'Header',
  inject: ['reload'],
  props: {
    spaces: { type: Array, default: () => [] },
    space: { type: Object, default: () => ({}) },
    tenant: { type: Object, default: () => ({}) },
    userInfo: { type: Object, default: () => ({}) },
  },
  data() {
    return {
      spaceName: [],
      isActive: '',
      title: '发电装备质量智能分析平台',
      isUserViewer: true, // 是否为租户视图or管理员视图
      setting: {
        expandTrigger: 'hover',
        value: 'id',
        label: 'short_name',
        children: 'spaces'
      }
    };
  },
  computed: {
    ...get('router/*'),
    ...get('style/*'),
    isDataMenu() {
      return (this.isActive === 'FileManage') || (this.isActive === 'DatasetList') || (this.isActive === 'ManualAnnotationList');
    },
    calcHeaderStyle() {
      let headStyle = { '--header-bg-color': this.autoStyle.header_color };
      if (this.autoStyle.platform_name === 'DaoCloud AI Platform') {
        headStyle = {
          ...headStyle,
          padding: '0 0 20px 0'
        };
      }
      return headStyle;
    },
    // logo样式
    calcLogo() {
      let logoStyle = {};
      if (this.autoStyle.platform_name === 'DaoCloud AI Platform') {
        logoStyle = {
          height: '40px',
          marginTop: '-4px',
          marginRight: '10px'
        };
      }
      return logoStyle;
    },
    spacesList() {
      return this.spaces;
    }
  },

  watch: {
    // space: {
    //   immediate: true,
    //   handler(space) {
    //     this.spaceName = space.name;
    //   },
    // },
    activeName: {
      immediate: true,
      handler(str) {
        this.isActive = str;
      },
    },
  },

  created() {
    // 初始化租户/项目组
    this.spaceName = [this.tenant.id, this.space.id];
    // 刷新初始化，获取之前的视图
    const isUserViewer = window.localStorage.getItem('USER_INFO_VIEWER');
    if (isUserViewer !== null && isUserViewer !== undefined && isUserViewer !== '') {
      this.isUserViewer = isUserViewer === 'true';
      store.set('space/isUserViewer', isUserViewer === 'true');
    }
  },
  methods: {
    handleSpace(name) {
      const curTenant = this.spacesList.find(item => item.id === name[0]);
      console.log(curTenant);
      const command = curTenant.spaces.find(item => item.id === name[1]);
      console.log(command);
      store.dispatch('space/setTenant', curTenant);
      StorageService.saveTenant(curTenant);
      store.dispatch('space/setSpace', command);
      StorageService.saveSpace(command);
      this.isActive = '';
      PermissionService.getPermission(command.id).then(() => {
        this.menuList = this.$store.state.permission.permission.permissions;
        this.$emit('updateMenu');
        const routerName = this.menuList[0].menu[0].route_name;
        if (this.$route.name === routerName) {
          // window.location.reload();
          this.reload();
        } else {
          this.$router.push({
            name: routerName
          });
        }
      });
    },
    // 切换space
    // handleSpaceCommand(command) {
    //   console.log(command);
    //   store.dispatch('space/setSpace', command);
    //   StorageService.saveSpace(command);
    //   this.isActive = '';
    //   if (this.$route.name === 'Homepage') {
    //     window.location.reload();
    //   } else {
    //     this.$router.push('Homepage');
    //   }
    // },
    // 个人信息
    handleCommand(command) {
      if (command === "exit") {
        AuthService.logout();
      } else if (command === 'Document') {
        // this.$router.push(command);
        let urlPath = '';
        if (window.location.hostname === 'localhost') {
          urlPath = 'http://10.50.120.5:38449/v1/developer-standard.html';
        } else {
          urlPath = `${window.location.origin}/v1/developer-standard.html`;
        }
        window.open(urlPath, "_blank");
      } else {
        this.isActive = '';
        this.$router.push({
          name: command
        });
      }
    },
    // 跳转对应页面
    goItemPage(page) {
      this.isActive = page;
      this.$router.push(page);
    },
    async changeViewer() {
      this.isUserViewer = !this.isUserViewer;
      if (this.isUserViewer) {
        await AuthService.getUserSpaces();
        this.spaceName = [this.tenant.id, this.space.id];
        const spacetemp = window.localStorage.getItem('SPACE');
        if ((!spacetemp || spacetemp === '{}' || spacetemp === 'undefined')) {
          this.$router.push({ name: 'Welcome' });
        }
      }
      // 管理员or租户视图状态存储
      store.set('space/isUserViewer', this.isUserViewer);
      window.localStorage.setItem('USER_INFO_VIEWER', this.isUserViewer);
    }
  },
};
</script>

<style lang="scss" scoped>
.app-header {
  width: 100%;
  height: 100%;
  padding: 0 20px;
  box-sizing: border-box;
  background-color: var(--header-bg-color);
  .header_list {
    display: flex;
    .nav_item_platform {
      display: flex;
      align-items: center;
      color: #fff;
      font-size: 16px;
      p {
        cursor: pointer;
        margin-right: 20px;
      }
      p:nth-of-type(2),
      p:nth-of-type(3) {
        color: gray;
      }
    }
    .nav_item {
      flex: 1;
    }
    .company_box {
      float: left;
      height: 30px;
      padding: 5px 0;
      overflow: hidden;
      cursor: pointer;
      img {
        height: 24px;
        float: left;
        margin-top: 3px;
        margin-right: 13px;
        background-repeat: no-repeat;
        background-size: contain;
        background-position: center;
      }
      .title {
        height: 20px;
        border-left: 1px solid #ababab;
        padding-left: 13px;
        line-height: 20px;
        font-size: 14px;
        margin-top: 5px;
        color: #ccd1d9;
        overflow: hidden;
      }
    }
    .space_box {
      height: 26px;
      line-height: 26px;
      text-align: center;
      // padding: 0 15px;
      margin-top: 8px;
      overflow: hidden;
      cursor: pointer;
      // &:hover{
      //   border-radius: 3px;
      //   background: #3d444f;
      //   color: #ffffff;
      //   opacity: .9;
      // }
      .spaceName {
        font-size: 14px;
        color: #ccd1d9;
        overflow: hidden;
      }
    }
    .user_box {
      height: 32px;
      line-height: 32px;
      padding: 0 10px;
      margin-top: 4px;
      float: right;
      overflow: hidden;
      cursor: pointer;
      .space-dropdown:hover {
        border-radius: 3px;
        background: #3d444f;
        color: #ffffff;
        opacity: 0.9;
      }
      .userName {
        font-size: 14px;
        color: #ccd1d9;
        border-left: 1px solid #595f69;
        padding-left: 10px;
        overflow: hidden;
      }
      .change-viewer {
        color: #ccd1d9;
        font-size: 14px;
        padding-right: 10px;
        cursor: pointer;
        border-right: 1px solid #595f69;
      }
      .change-viewer:hover {
        color: #507cf6;
      }

      .el-cascader {
        line-height: unset;
        /deep/ .el-input__icon {
          line-height: unset;
        }
      }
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
    // /deep/ .space-select .el-input,/deep/ .space-select .el-input--suffix {
    //   height: 26px;
    //   line-height: 26px;
    // }
    // /deep/ .space-select .el-input__suffix {
    //   top: 5px;
    // }
  }
}
</style>
