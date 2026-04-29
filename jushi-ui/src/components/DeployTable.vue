<template>
  <section class="deploy-card card">
    <div class="panel-title deploy-title">
      <div>
        <h3>部署实例管理</h3>
        <p>查看推理实例状态、资源申请、NodePort 与常用运维操作</p>
      </div>
      <RouterLink to="/create">
        <button class="btn primary-lg">＋ 创建推理实例</button>
      </RouterLink>
    </div>

    <div class="deploy-list" v-if="items.length">
      <article class="deploy-item" v-for="d in items" :key="d.name">
        <div class="deploy-main">
          <div class="deploy-name-row">
            <span class="name">{{ d.name }}</span>
            <span class="tag">{{ d.deployType }}</span>
          </div>
          <div class="deploy-meta">
            <span>创建人：{{ d.creator }}</span>
            <span>创建时间：{{ d.createdAt }}</span>
          </div>
          <div class="minor log-path">{{ d.log_path }}</div>
        </div>

        <div class="deploy-resource">
          <div class="resource-title">资源申请</div>
          <div class="resource-value">GPU: {{ d.gpu }}</div>
          <div class="minor">{{ d.gpuType }}</div>
          <div class="port-list" v-if="d.ports?.length">
            <span v-for="p in d.ports" :key="p.name">{{ p.name }}: {{ p.port }}</span>
          </div>
          <div class="minor" v-else>暂无端口信息</div>
        </div>

        <div class="deploy-status">
          <div class="resource-title">状态</div>
          <span class="status-pill" :class="statusClass(d.status)">{{ d.status }}</span>
        </div>

        <div class="deploy-actions">
          <RouterLink :to="`/retrieve?name=${d.name}`">
            <button class="btn soft">详情</button>
          </RouterLink>
          <button class="btn soft orange-btn" @click="$emit('reset', d.name)">重启</button>
          <button class="btn soft danger-btn" @click="$emit('release', d.name)">释放</button>
        </div>
      </article>
    </div>

    <div class="empty" v-else>暂无部署实例</div>
  </section>
</template>

<script setup>
defineProps({ items: { type: Array, default: () => [] } })
defineEmits(['reset', 'release'])
const statusClass = s => s === 'Running' ? 'running' : s === 'Pending' ? 'pending' : 'failed'
</script>
