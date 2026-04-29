<template>
  <div id="app" class="dap_div" :style="{ ...calcAppStyle }">
    <license-banner :status="licenseStatus" :days="licenseDays" />
    <router-view v-if="isRouterAlice" />
  </div>
</template>

<script>
import AuthService from "@/services/auth.service";
import PermissionService from "@/services/permission.service";
import store from "@/store";
import StorageService from "@/services/storage.service";
import LicenseBanner from "@/components/license-banner.vue";
import { getLicenseStatus } from "@/services/license.service";
import { getLicenseStatusType } from "@/utils/license";

export default {
  components: { LicenseBanner },
  provide() {
    return {
      reload: this.reload,
    };
  },
  data() {
    return {
      licenseStatus: "", // 横幅类型：'', 'expired', 'nearly'
      licenseDays: 0, // 剩余天数
      icoImage: require("./assets/img/decLogo.png"), // eslint-disable-line
      headerLogoImage: require("./assets/img/new-logo.png"), // eslint-disable-line
      loginLogoImage: require("./assets/img/login-logo.png"), // eslint-disable-line
      isRouterAlice: true,
      licenseBanner: {
        status: "", // 可改为 'expired'、'nearly' 或 ''
        days: 3,
      },
    };
  },
  async created() {
    this.getStyleOption();
    this.reloadUser();

    // 【新增 License 检查逻辑：未注册/未激活绝不弹横幅】
    try {
      const { data } = await getLicenseStatus();
      // 只要没激活/注册，横幅绝不显示
      if (!data.status || !data.content || !data.content.notAfter) {
        this.licenseStatus = "";
        this.licenseDays = 0;
      } else {
        // 已注册，根据剩余时间判断横幅类型
        const notAfter = data.content.notAfter;
        const { status, days } = getLicenseStatusType(notAfter, 7); // 7天为到期预警线
        this.licenseStatus = status;
        this.licenseDays = days;
      }
    } catch (e) {
      this.licenseStatus = "";
      this.licenseDays = 0;
    }
    // =======================================
  },
  mounted() {
    // 监听租户切换
    if (window.__POWERED_BY_QIANKUN__) {
      // eslint-disable-line
      window.wex.on(
        "spaceSelect",
        (spaceSelect) => {
          if (spaceSelect && JSON.stringify(spaceSelect) !== "{}") {
            const { space, tenant } = spaceSelect;
            this.$store.dispatch("space/setSpace", space);
            this.$store.dispatch("space/setTenant", tenant);
            // 重新请求菜单接口
            PermissionService.getPermission(space.id).then(() => {
              const list = this.$store.state.permission.permission.permissions;
              const menuList = list.map((x) => x.menu).flat();
              const isHavePermission = menuList.some(
                (item) => item.route_name === this.$route.name
              );
              if (isHavePermission) {
                this.reload();
              } else {
                this.reload();
                const routerName = list[0].menu[0].route_name;
                this.$router.push({
                  name: routerName,
                });
              }
            });
          }
        },
        this
      );
    }
  },
  computed: {
    calcAppStyle() {
      const height = !window.__POWERED_BY_QIANKUN__
        ? "100%"
        : "calc(100vh - 40px)"; // eslint-disable-line
      return { height: height };
    },
  },
  methods: {
    // 自定义主题样式
    getStyleOption() {
      AuthService.getStyleOption().then((res) => {
        let autoStyle = {
          platform_name: "发电装备质量智能分析平台",
          header_color: "#141416",
          left_color: "#282828",
          left_color_hover: "#08CA8E",
          show_child_system: true,
          ico: this.icoImage,
          logo: this.headerLogoImage,
          loginLogo: this.loginLogoImage,
        };
        // 判断是否使用自定义的样式
        if (res.platform_name) {
          if (window.location.hostname === "localhost") {
            const api = process.env.VUE_APP_API_ANNOTATION;
            res.ico = `${api}${res.ico}`;
            res.logo = `${api}${res.logo}`;
            res.loginLogo = res.ico;
          } else {
            res.ico = `${window.location.origin}${res.ico}`;
            res.logo = `${window.location.origin}${res.logo}`;
            res.loginLogo = res.ico;
          }
          autoStyle = res;
        }
        document.title = autoStyle.platform_name;
        const link = document.querySelector("link[rel*='icon']") || document.createElement("link");
        link.type = "image/x-icon";
        link.rel = "shortcut icon";
        link.href = autoStyle.ico;
        document.getElementsByTagName("head")[0].appendChild(link);
        store.set("style/autoStyle", autoStyle);
      });
    },
    async reloadUser() {
      if (this.$route.path === "/login") return;
      const r = (await AuthService.getUserSpaces()) || [];
      if (r.length === 0) {
        store.set("permission/error_info", "noTenant");
        StorageService.saveErrorInfo("noTenant");
        this.$router.push({
          name: "Welcome",
        });
      } else if (r.every((item) => item.spaces && item.spaces.length === 0)) {
        store.set("permission/error_info", "noSpace");
        StorageService.saveErrorInfo("noSpace");
        this.$router.push({
          name: "Welcome",
        });
      } else {
        const space_id = store.get("space/space").id;
        await PermissionService.getPermission(space_id);
        this.loadingStatus = false;
        const res = this.$store.state.permission.permission;
        const menuList = res.permissions;
        const status = res.role_status;
        if (status === false) {
          store.set("permission/error_info", "disable");
          StorageService.saveErrorInfo("disable");
          this.$router.push({
            name: "Welcome",
          });
        } else if (status === null) {
          store.set("permission/error_info", "noMenu");
          StorageService.saveErrorInfo("noMenu");
          this.$router.push({
            name: "Welcome",
          });
        } else if (menuList.length) {
          store.set("permission/error_info", null);
          StorageService.saveErrorInfo(null);
          const routerName = menuList[0].menu[0].route_name;
          this.$router.push({
            name: routerName,
          });
        } else {
          store.set("permission/error_info", "noMenu");
          StorageService.saveErrorInfo("noMenu");
          this.$router.push({
            name: "Welcome",
          });
        }
      }
      this.reload();
    },
    reload() {
      this.isRouterAlice = false;
      this.$nextTick(() => {
        this.isRouterAlice = true;
      });
    },
  },
};
</script>
<style>
</style>
