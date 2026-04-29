<template>
  <div class="aside_box" :style="{...calcAsideStyle}">
    <el-menu :default-openeds="defaultId" class="list_container" :collapse="collapse" :background-color="calcAsideStyle['--aside-box-bg-color']" text-color="#c8cfdb" :default-active="activeName">
      <div class="tenant">
        <span v-if="userInfo.platform_role === 'platform_admin' && qiankun" class="change-viewer" @click="changeViewer">{{isUserViewer ? '切换为管理员视图' : '切换为项目组视图'}}</span>
        <!-- <el-cascader v-if="isUserViewer" size="small" class="space-select" v-model="spaceName" :options="spaces" :props="setting" @change="handleSpace"></el-cascader> -->
      </div>
      <el-submenu class="menu_box" popper-class="custom-popper" v-for="(menuItem) in menuList" :key="menuItem.route_name" :index="menuItem.id">
        <template slot="title">
          <i class="newiconfont" :class="menuItem.icon_class"></i>
          <span slot="title" style="padding-left:10px">{{menuItem.name}}</span>
        </template>
        <!-- <div class="menu_title">{{menuItem.title}}</div> -->
        <!-- 权限 -->
        <ul class="menu_list" v-if="menuItem.route_name === 'systemCenter' && userInfo.platform_role === 'platform_member'">
          <el-menu-item class="menu_item" v-for="(menu) in menuItem.menu" :key="menu.id" v-show="menu.isPublic" :class="{active: menu.route_name === activeName}" @click="switchMenu(menu)">
            <i class="iconfont" :class="menu.icon_class"></i>
            <span class="name">{{menu.name}}</span>
          </el-menu-item>
        </ul>
        <!-- 其他 -->
        <ul class="menu_list" v-else :style="{...calcAsideStyle}">
          <el-menu-item class="menu_item" v-for="(menu) in menuItem.menu" :key="menu.id" :index="menu.id" :class="{active: menu.route_name === activeName}" @click="switchMenu(menu)">
            <i class="newiconfont" :class="menu.icon_class"></i>
            <span class="name">{{menu.name}}</span>
          </el-menu-item>
        </ul>
      </el-submenu>
    </el-menu>
    <!-- <el-menu v-else class="list_container" :background-color="calcAsideStyle['--aside-box-bg-color']" text-color="#c8cfdb" :default-active="'1'">
      <el-menu-item class="menu_item" index="1">
        <i class="newiconfont icon-yonghu"></i>
        <span class="name">首页</span>
      </el-menu-item>
    </el-menu> -->
    <div class="scaling" :class="revert" @click="choose">
      <div class="up" :class="revertTri"></div>
      <i style="display:block;height:40px;line-height:40px" :class="arrow"></i>
      <div class="down" :class="revertTri"></div>
    </div>
  </div>
</template>

<script>
import { mapState } from 'vuex';
import { get } from 'vuex-pathify';
// eslint-disable-next-line
import AuthService from '@/services/auth.service';
import StorageService from '@/services/storage.service';
import { ADMIN_MENU_LIST } from '@/config/constants';
import store from '@/store/index';
import PermissionService from '@/services/permission.service';

export default {
  name: 'Aside',
  data() {
    return {
      menuList: [],
      collapse: false,
      defaultId: [], // 默认展开id
      isEmpty: false,
      spaceName: [],
      setting: {
        expandTrigger: 'hover',
        value: 'id',
        label: 'short_name',
        children: 'spaces'
      },
    };
  },

  computed: {
    ...mapState({
      ...get('auth/*'),
      ...get('space/*'),
      ...get('router/*'),
      ...get('style/*'),
      permission: state => state.permission.permission.permissions,
    }),
    calcAsideStyle() {
      return { '--aside-box-bg-color': this.autoStyle.left_color, "--menu-item-bg-color-hover": this.autoStyle.left_color_hover };
    },
    arrow() {
      return this.collapse ? 'newiconfont icon-indent' : 'newiconfont icon-outdent';
    },
    revert() {
      return this.collapse ? 'revertOut' : '';
    },
    revertTri() {
      return this.collapse ? 'revertOutTri' : '';
    },
    // 管理员or租户视图
    userViewerStatus() {
      return this.isUserViewer;
    }
  },
  watch: {
    userViewerStatus(newVal) {
      if (newVal) {
        // this.menuList = this.$store.state.permission.permission.permissions;
        this.calcMenuList();
        this.defaultId = [];
        this.defaultId.push(this.menuList[0].id);
        const routerName = this.menuList[0].menu[0].route_name;
        this.$router.push({
          name: routerName,
        });
      } else {
        this.menuList = ADMIN_MENU_LIST.LIST;
        this.$router.push({
          name: 'Homepage',
        });
        this.defaultId = [];
        this.defaultId.push(this.menuList[0].id);
      }
    },
  },
  mounted() {
    // const tenant = first(this.spaces);
    // this.spaceName = [tenant.id, this.space.id];
    // 菜单判断
    const isUserViewer = window.localStorage.getItem('USER_INFO_VIEWER');
    if (isUserViewer !== null && isUserViewer !== undefined && isUserViewer !== '') {
      this.isUserViewer = isUserViewer === 'true';
      store.set('space/isUserViewer', isUserViewer === 'true');
      if (isUserViewer === 'true') {
        this.calcMenuList();
        const routerName = this.menuList[0].menu[0].route_name;
        this.$router.push({
          name: routerName,
        });
      } else {
        this.menuList = ADMIN_MENU_LIST.LIST;
        this.$router.push({
          name: 'Homepage',
        });
      }
    } else {
      this.calcMenuList();
      this.defaultId = [];
      this.defaultId.push(this.menuList[0].id);
    }
  },

  destroyed() {
    this.menuList = [];
  },
  methods: {
    // 租户视图菜单
    calcMenuList() {
      const permissionList = this.$store.state.permission ? this.$store.state.permission.permission.permissions : '';
      if (!permissionList || permissionList.length === 0) {
        // 无权限则是欢迎页
        this.menuList = [{
          name: '首页',
          route_name: 'Welcome',
          id: '100',
          icon_class: 'icon-jiankongkanban',
          menu: [],
        }];
      } else {
        // 否则为系统页
        this.menuList = this.$store.state.permission.permission.permissions;
      }
    },
    switchMenu(item) {
      this.selectNav = item.route_name;
      // 跳转到相关页面
      this.$router.push({ name: item.route_name });
    },
    choose() {
      this.collapse = !this.collapse;
    },
    updateMenu() {
      this.menuList = this.$store.state.permission.permission.permissions;
      const routerName = this.menuList[0].menu[0].route_name;
      this.$router.push({
        name: routerName,
      });
    },
    async changeViewer() {
      const spacetemp = window.localStorage.getItem('SPACE');
      const isUserViewer = !this.isUserViewer;
      if (isUserViewer) {
        await AuthService.getUserSpaces();
        this.spaceName = [this.tenant.id, this.space.id];
        if ((!spacetemp || spacetemp === '{}' || spacetemp === 'undefined')) {
          this.$router.push({ name: 'Welcome' });
        }
      }
      // 子应用视图切换通知主应用更新租户列表
      window.wex.mapMutations.setViewEvent(isUserViewer);
      // 管理员or租户视图状态存储
      store.set('space/isUserViewer', isUserViewer);
      window.localStorage.setItem('USER_INFO_VIEWER', isUserViewer);
    },
    handleSpace(name) {
      const curTenant = this.spaces.find(item => item.id === name[0]);
      console.log(curTenant);
      const command = curTenant.spaces.find(item => item.id === name[1]);
      console.log(command);
      store.dispatch('space/setSpace', command);
      StorageService.saveSpace(command);
      this.isActive = '';
      PermissionService.getPermission(command.id).then(() => {
        this.menuList = this.$store.state.permission.permission.permissions;
        this.$emit('updateMenu');
        const routerName = this.menuList[0].menu[0].route_name;
        if (this.$route.name === routerName) {
          window.location.reload();
        } else {
          this.$router.push({
            name: routerName
          });
        }
      });
    },
  },
};
</script>

<style lang="scss" scoped>
.aside_box {
  // width: 100%;
  height: 100%;
  position: relative;
  // background-color: #18243C ;
  display: flex;
  flex-direction: column;
  background-color: var(--aside-box-bg-color);
  .tenant {
    display: flex;
    flex-direction: column;
    align-items: center;
    .change-viewer {
      color: #ccd1d9;
      font-size: 14px;
      cursor: pointer;
      margin: 10px 0;
    }
    .change-viewer:hover {
      color: #08CA8E;
    }
  }
  .list_container {
    flex: 1;
    // width: 100%;
    padding: 10px 0;
    overflow-y: auto;
    border-right: 1px;
    scrollbar-width: none;
    -ms-overflow-style: none;
    &::-webkit-scrollbar {
      display: none;
    }
    &:not(.el-menu--collapse) {
      width: 200px;
    }
    .menu_box {
      width: 100%;
      padding: 5px 0 5px 0;
      box-sizing: border-box;
      overflow: hidden;
      .menu_title {
        padding-left: 14px;
        height: 28px;
        line-height: 34px;
        font-size: 12px;
        color: #c8cfdb;
      }
    }
  }
  // }
  .scaling {
    position: absolute;
    top: 50%;
    right: 0;
    transform: translateY(-50%);
    width: 20px;
    height: 40px;
    color: #9ba0b9;
    line-height: 40px;
    text-align: center;
    bottom: 0;
    cursor: pointer;
    background-color: #f1f3f6;
    .up {
      width: 0px;
      height: 0px;
      border: 100px solid #000;
      //transform: translateY(-4px);

      border-width: 5px 20px 0px 0px;
      border-top-color: transparent;
      // border-bottom-color: yellow;
      // border-left-color: blue;
      border-right-color: #f1f3f6;
      position: absolute;
      top: -5px;
    }
    .down {
      width: 0px;
      height: 0px;
      //transform: translateY(-5px);
      border: 100px solid transparent;
      border-width: 0px 20px 5px 0px;
      border-top-color: transparent;
      // border-bottom-color: yellow;
      // border-left-color: green;
      border-right-color: #f1f3f6;
      position: absolute;
      bottom: -5px;
    }
    .revertOutTri {
      border-right-color: var(--aside-box-bg-color);
      z-index: 10;
      transform: scaleX(-1);
    }
  }
  .revertOut {
    background-color: var(--aside-box-bg-color);
    right: -20px;
    z-index: 10;
  }
}
// .custom-popper .menu_item:active {
  // background-color: var(--menu-item-bg-color-hover) !important;
// }
.menu_item {
  height: 44px;
  line-height: 44px;
  font-size: 14px;
  .iconfont {
    color: #9ba0b9;
    margin-right: 10px;
    font-size: 16px;
  }
  &:hover {
    background-color: #464646 !important;
    color: #fff;
    .iconfont {
      color: #eceff3;
    }
  }
  &.active {
    background-color: var(--menu-item-bg-color-hover) !important;
    color: #fff;
    .iconfont {
      color: #eceff3 !important;
    }
  }
  .name {
    padding-left: 10px;
  }
}
.active {
  color: #fff !important;
}
</style>
