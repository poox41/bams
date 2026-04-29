<!--
 * @Description:
 * @Version: 2.0
 * @Autor: mayako
 * @Date: 2020-03-03 12:42:43
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-04-19 18:13:00
-->
<template>
  <div class="paas_side-menu-box">
    <div class="nav-button" @click="change()"><i class="el-icon-s-fold"></i></div>
    <div class="paas-logo">

    </div>
    <div>
      <div v-if="show" class="Mongolia" @click="close()">

      </div>
      <transition name="slide-fade">
        <div v-if="show" class="paas_navmenu">
          <div class="ihvwor">
            <a v-for="(item,i) in newMenu" :key="item.path" class="sc-AxhUy fEZFpM menu-button ckiPvA" :class="{ 'is-active': item.active }" target="_self">
              <span v-if="item.path==='self'" class="hhIcmc" @click="changePs(i)">
                <span class="cxTPaQ"><i :class="item.icon"></i>
                </span>
                <span class="glmuvk">{{ showTitle(item) }}</span>
                <i class="el-icon-arrow-right"></i></span>
              <span v-if="item.path==='/home'" class="hhIcmc" @click="gotoHome(i)">
                <span class="cxTPaQ"><i :class="item.icon"></i>
                </span>
                <span class="glmuvk" v-text="$t('sidebar.home')"></span></span>
              <span v-if="item.path!=='self'&&item.path!=='/home'" class="hhIcmc" @click="goto(item.name,item.path,i)">
                <span class="cxTPaQ"><i :class="item.icon"></i>
                </span>
                <span class="glmuvk">{{ showTitle(item) }}</span></span>
            </a>
          </div>

        </div>
      </transition>
      <transition name="slide-fade2" @enter="psEnter" @before-leave="psLeave">
        <div v-if="show2" class="ps-div">

        </div>
      </transition>
    </div>
  </div>
</template>

<script>
import { showTitle } from './utils'

export default {
  name: 'NavMenu',
  props: {
    // 激活菜单的 name 值
    active: {
      type: Boolean,
      default: true
    },
    menu: {
      type: Array,
      default () {
        return []
      }
    }
  },
  data () {
    return {
      show: true,
      show2: false,
      hackHistory: false,
      newMenu: [],
      tmp: 0
    }
  },
  watch: {
    menu (data) {
      const menu = this.$_.cloneDeep(data)
      menu.push({
        active: false,
        icon: 'el-icon-s-home',
        name: 'home',
        path: '/home',
        home: true
      })
      this.newMenu = menu
    }
  },
  mounted () {
    this.show = this.active
    const menu = this.$_.cloneDeep(this.menu)
    // TODO:做标记保证home路由能正常加载
    if (this.$route.path === '/home') {
      this.hackHistory = true
    }
    // mock
    menu.push({
      active: false,
      icon: 'el-icon-s-home',
      name: 'home',
      path: '/home',
      home: true
    })
    this.newMenu = menu
  },
  methods: {
    initMenu (menu) {
      const i = []
      i.push({
        name: 'ps',
        active: false,
        icon: 'el-icon-s-grid',
        path: 'self'
      })
      menu.forEach((element) => {
        i.push({
          name: element.name,
          path: element.path,
          icon: element.icon,
          active: element.active ? element.active : false
        })
      })
      return i
    },
    showTitle (item) {
      return showTitle(item, this)
    },
    gotoHome(i) {
      this.changeActive(i)
      this.closePs()
      // TODO:如果一开始没有加载过home，则用router.push做第一次跳转，后续就可以用history api跳转了
      if (!this.hackHistory) {
        // window.history.pushState({}, 'home', '/home')
        this.$router.push({ name: 'home' })
        this.hackHistory = false
      } else {
        // this.$router.push({ name: 'home' })
        window.history.pushState({}, 'home', '/home')
      }
    },
    changeZindex (x) {
      document.querySelector('.ps-div').style.zIndex = x
    },
    psEnter () {
      // this.changeZindex(10000)
    },
    psLeave () {
      this.changeZindex(9999)
    },
    changePs (i) {
      this.changeActive(i)
      if (this.show2) {
        this.changeZindex(9999)
        setTimeout(() => {
          this.show2 = false
        }, 50)
      } else {
        this.show2 = true
        setTimeout(() => {
          this.changeZindex(10000)
        }, 400)
      }
    },
    showPs () {
      this.show2 = true
    },
    closePs () {
      this.show2 = false
    },
    close () {
      this.show = false
      this.show2 = false
    },
    changeActive (i) {
      this.newMenu[this.tmp].active = false
      this.newMenu[i].active = true
      this.tmp = i
    },
    change () {
      this.show = !this.show
      if (this.show2) {
        this.show2 = false
      }
    },
    goto (title, href, i) {
      this.changeActive(i)
      this.closePs()
      window.history.pushState({}, title, href)
    },
    // 选择菜单（MenuItem）时触发 父级组件 on-select	返回值 name
    handleSelect (name) {
      this.$emit('on-select', name)
    }
  }
}
</script>

<style scoped>
.paas-logo {
  padding-bottom: 8px;
  padding-top: 8px;
}
.slide-fade-enter-active {
  transition: all 0.3s;
}
.slide-fade-leave-active {
  transition: all 0.8s;
}
.slide-fade-enter, .slide-fade-leave-to
/* .slide-fade-leave-active for below version 2.1.8 */ {
  transform: translate(-200px);
  opacity: 0;
}
.slide-fade2-enter-active {
  transition: all 0.3s;
}
.slide-fade2-leave-active {
  transition: all 0.3s;
}
.slide-fade2-enter, .slide-fade2-leave-to
/* .slide-fade-leave-active for below version 2.1.8 */ {
  transform: translate(-960px);
  opacity: 0;
}
.paas_side-menu-box {
  width: 200px;
  background-color: #272d39;
  position: absolute;
  left: 0px;
}
.paas-logo {
  display: inline-block;
  height: 40px;
  width: 144px;
  float: left;
  text-align: center;
  box-sizing: border-box;
}
.paas_side-menu-box .nav-button {
  height: 40px;
  background-color: transparent;
  font-size: 30px;
  line-height: 40px;
  text-align: center;
  width: 40px;
  color: #dcdfe6;
  float: left;
  cursor: pointer;
}
.paas_side-menu-box .paas_navmenu {
  height: calc(100vh - 40px);
  width: 200px;
  /* background: white; */
  background: #1f2630;
  position: absolute;
  top: 40px;
  z-index: 10000;
}
.paas_side-menu-box .ps-div {
  height: 480px;
  width: 960px;
  /* background: white; */
  background: rgba(31, 38, 48, 1);
  box-shadow: 0px 2px 4px 0px rgba(0, 0, 0, 0.2);
  border-radius: 0px 6px 6px 0px;
  position: absolute;
  top: 40px;
  left: 200px;
  z-index: 9999;
}
.ckiPvA {
  height: 50px;
  line-height: 50px;
  padding-left: 30px;
  padding-right: 15px;
  padding-top: 0;
  padding-bottom: 0;
}
.ihvwor {
  flex: 1 1 0%;
  padding: 8px 0px;
  overflow: auto;
  padding-top: 0px;
}
.fEZFpM {
  box-sizing: border-box;
  line-height: 50px;
  cursor: pointer;
  font-family: inherit;
  font-size: 12px;
  vertical-align: middle;
  text-align: left;
  color: rgb(85, 85, 85);
  display: block;
  width: 100%;
  text-overflow: ellipsis;
  white-space: nowrap;
  outline: medium;
  background: none;
  text-decoration: none;
  transition: all 0.3s ease-out 0s;
  border-width: initial;
  border-style: none;
  border-color: initial;
  border-image: initial;
  overflow: hidden;
}
.fEZFpM.is-active {
  background: rgba(0, 0, 0, 0.2);
  text-decoration: none;
}
.fEZFpM.is-active  .cxTPaQ {
  color: #0099ff;
}
.cxTPaQ {
  display: inline-block;
  width: 20px;
  font-size: 16px;
  text-align: left;
  /* height: 20px; */
  margin-right: 8px;
}
.iitbBy {
  line-height: 1.5;
  font-family: 'Helvetica Neue', 'Luxi Sans', 'DejaVu Sans', Tahoma,
    'Hiragino Sans GB', STHeiti, 'Microsoft YaHei', sans-serif;
  font-size: 12px;
  text-rendering: optimizelegibility;
  -webkit-font-smoothing: antialiased;
}
.glmuvk {
  display: inline-block;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1 1 0%;
  overflow: hidden;
}
.hhIcmc {
  display: flex;
  -webkit-box-align: center;
  align-items: center;
}
.menu-button:hover .cxTPaQ {
  color: #0099ff;
}
.fEZFpM:hover {
  color: rgb(17, 17, 17);
}

.fEZFpM,
.fEZFpM:link,
.fEZFpM:visited,
.fEZFpM:hover {
  color: rgb(51, 51, 51);
  font-size: 14px;
  /* font-weight: 500; */
  color: rgba(255, 255, 255, 1);
}

.fEZFpM:hover {
  /* background-color: rgb(245, 245, 245); */
  background: rgba(0, 0, 0, 0.2);
}

.fEZFpM:hover {
  text-decoration: none;
}
.Mongolia {
  position: fixed;
  top: 40px;
  left: 0px;
  right: 0px;
  bottom: 0px;
  z-index: 9998;
  background-color: rgba(0, 0, 0, 0.2);
  visibility: visible;
  opacity: 1;
  transition: opacity 0.25s ease-in-out 0s;
}
</style>
