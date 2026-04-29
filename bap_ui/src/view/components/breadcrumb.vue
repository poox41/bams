<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2021-12-21 15:46:10
 * @LastEditors: liuhongbin
 * @LastEditTime: 2022-02-26 11:21:59
-->
<template>
  <div class="breadcrumb" v-if="breadcrumbList.length > 1">
    <el-breadcrumb separator="/">
      <template v-for="(item,index) in breadcrumbList">
        <el-breadcrumb-item :to="{ path: item.path }" replace :key="index" v-if="item.name">{{item.label}}</el-breadcrumb-item>
      </template>

    </el-breadcrumb>
  </div>

</template>
<script>
import { mapState } from 'vuex';
import { get } from 'vuex-pathify';

export default {
  name: 'Breadcrumb',
  computed: {
    ...mapState({
      ...get('router/*'),
    }),
  },
};
</script>
<style scoped lang="scss">
.breadcrumb {
  padding-left: 20px;
  margin: 0 20px 10px;
}
</style>
