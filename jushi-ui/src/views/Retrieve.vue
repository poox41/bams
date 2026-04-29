<template><PageTitle title="部署精准查询" icon="⌕">POST /api/deploy/retrieve</PageTitle><div class="card form"><div class="field"><label>Deployment Name</label><input class="input" v-model="name"></div><button class="btn" @click="query">查询实例详情</button><pre class="json" style="margin-top:20px">{{ JSON.stringify(result,null,2) }}</pre></div></template>
<script setup>
import { onMounted,ref } from 'vue';import { useRoute } from 'vue-router';import PageTitle from '@/components/PageTitle.vue';import { retrieveDeploy } from '@/api/deploy';
const route=useRoute();const name=ref(route.query.name||'nvidia-cuda-a8f21c');const result=ref({});async function query(){if(!name.value)return;result.value=await retrieveDeploy(name.value).catch(e=>e)}onMounted(query)
</script>
