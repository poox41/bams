<!--
 * @Description:
 * @Version: 2.0
 * @Autor: liyumeng
 * @Date: 2022-02-17 17:31:32
 * @LastEditors: liyumeng
 * @LastEditTime: 2022-03-14 16:01:13
-->
<template functional>
  <div class="pro-info">
    <div class="cells">
      <p>项目名称</p>
      <span>{{ props.projectData.name }}</span>
    </div>
    <div class="cells">
      <p>创建人</p>
      <span>{{ props.projectData.username }}</span>
    </div>
    <div class="cells">
      <p>创建时间</p>
      <span>{{ props.projectData.created_at | timer }}</span>
    </div>
  </div>
</template>
<script>
import { momentDetail } from '@/plugins/moment'
export default {
  filters: {
    timer(v) {
      if (!v) return
      return momentDetail(v.valueOf() * 1000)
    }
  }

}
</script>
