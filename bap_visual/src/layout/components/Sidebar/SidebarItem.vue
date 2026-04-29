<template>
  <div class="menu-item-algin-style">
    <el-menu-item-group v-for="menu in MENU_GROUP" v-show="menu!=='权限'||(menu==='权限'&&is_admin === 'true')" :key="menu" :title="menu">
      <div v-if="show">
        <div v-for="route in routeList[menu].children" :key="route.path">
          <app-link :to="route.path">
            <el-menu-item :index="route.path" @click="closeMenu">
              <item :icon="route.icon||(route.meta&&route.icon)" :title="generateTitle(route.title)" />
            </el-menu-item>
          </app-link>
        </div>
      </div>
    </el-menu-item-group>
  </div>
</template>

<script>
import path from 'path'
import { isExternal } from '@/utils/validate'
import Item from './Item'
import AppLink from './Link'
import FixiOSBug from './FixiOSBug'
import { mapGetters, mapState } from 'vuex'
import { MENU_GROUP } from '@/config'
import { generateTitle } from '@/utils/index'

export default {
  name: 'SidebarItem',
  components: { Item, AppLink },
  mixins: [FixiOSBug],
  data () {
    return {
      MENU_GROUP: MENU_GROUP,
      routeList: [],
      show: false,
      is_admin: this.$storage.is_admin || ''
    }
  },
  computed: {
    ...mapGetters([
      'permission_routes'
    ]),
    ...mapState('permission', [
      'routes'
    ])
  },
  created () {},
  mounted () {
    this.getGroupName()
  },
  methods: {
    generateTitle,
    closeMenu() {
      this.$parent.openedMenus = []
    },
    resolvePath(routePath) {
      if (isExternal(routePath)) {
        return routePath
      }
      if (isExternal(this.basePath)) {
        return this.basePath
      }
      return path.resolve(this.basePath, routePath)
    },
    // 拿到分组名称
    getGroupName() {
      const object = this.routes
      MENU_GROUP.forEach((item, i) => {
        this.routeList[item] = object[item]
      })
      this.show = true
    }
  }
}
</script>

<style lang="scss" scoped>

/deep/ .el-submenu__icon-arrow {
  margin-top: -3px;
}
</style>

<style lang="scss">
 .el-menu {
      width: 200px;
      border-right: none;
  }
  .el-menu-item-group__title {
      color: #9BA3AF;
      font-size: 12px;
      padding: 9px 11px !important;
  }
  .el-menu-item {
    padding: 5px 18px 5px 25px !important;
    height: 30px;
    line-height: 19px;
  }
  .el-menu-item:focus,
  .el-menu-item:hover {
      background-color: #41464D !important;
  }
  .el-menu-item.is-active {
      color: #E4E7ED;
      background-color: #41464D !important;
  }

  .mesh-nav-left{
      width: 200px !important;
      border-right: none;
      background: #373B41;
      overflow-y: auto;
      .menu-icon {
          margin-right: 6px;
      }
  }
  .mesh-nav-left::-webkit-scrollbar {
    display: none; // 隐藏滚动条，不兼容火狐与ie
  }
  /* .hidden-scoll::-webkit-scrollbar {
    display: none; // 隐藏滚动条，不兼容火狐与ie
  } */
  .mesh-main {
      margin-left: 200px !important;
  }
</style>
