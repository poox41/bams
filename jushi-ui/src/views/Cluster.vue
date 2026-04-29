<template><PageTitle title="集群信息查询" icon="◎">POST /api/cluster</PageTitle><div class="card form"><button class="btn" @click="load">查询集群</button><pre class="json" style="margin-top:20px">{{ JSON.stringify(result,null,2) }}</pre></div></template>
<script setup>
import { ref } from 'vue';import PageTitle from '@/components/PageTitle.vue';import { getClusters } from '@/api/deploy';const result=ref({});async function load(){result.value=await getClusters().catch(e=>e)}
</script>
