<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  getDefaultSelectedOrgId,
  getDefaultSelectedProjectId,
  getStudentProjects,
  getStudentResourceTemplates,
  type StudentProjectItem,
  type StudentTemplateItem,
} from '@/api/student'

const router = useRouter()

const loading = ref(false)
const errorMessage = ref('')

const projects = ref<StudentProjectItem[]>([])
const templates = ref<StudentTemplateItem[]>([])

const selectedProjectId = ref('')
const selectedTemplateId = ref('')

const selectedProject = computed(() => {
  return projects.value.find((item) => item.id === selectedProjectId.value) || null
})

const selectedTemplate = computed(() => {
  return templates.value.find((item) => item.id === selectedTemplateId.value) || null
})

const currentOrgName = computed(() => {
  return selectedProject.value?.orgName || ''
})

async function loadPageData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [projectList, templateList] = await Promise.all([
      getStudentProjects(),
      getStudentResourceTemplates(),
    ])

    projects.value = projectList
    templates.value = templateList

    selectedProjectId.value = getDefaultSelectedProjectId(projectList)
    selectedTemplateId.value = templateList[0]?.id || ''

    getDefaultSelectedOrgId(projectList)
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '实验项目加载失败'
  } finally {
    loading.value = false
  }
}

function selectProject(id: string) {
  selectedProjectId.value = id
}

function selectTemplate(id: string) {
  selectedTemplateId.value = id
}

function launchEnvironment() {
  if (!selectedProject.value || !selectedTemplate.value) return

  router.push({
    path: `/student/launch/${selectedProject.value.id}`,
    query: {
      projectName: selectedProject.value.name,
      orgName: selectedProject.value.orgName,
      templateId: selectedTemplate.value.id,
      templateName: selectedTemplate.value.name,
      specId: String(selectedTemplate.value.specId),
    },
  })
}

onMounted(() => {
  loadPageData()
})
</script>

<template>
  <div class="page">
    <section class="page-banner">
      <h2>实验项目与资源选择</h2>
      <p>
        选择课程空间作为实验项目，再选择适合的资源模板，平台会自动帮你启动实验环境。
      </p>
    </section>

    <section v-if="loading" class="state-card">
      正在加载实验项目...
    </section>

    <section v-else-if="errorMessage" class="state-card error">
      {{ errorMessage }}
    </section>

    <section v-else class="layout-grid">
      <div class="panel">
        <div class="panel-title">实验项目</div>

        <div v-if="currentOrgName" class="org-tip">
          当前项目组：{{ currentOrgName }}
        </div>

        <div class="project-list">
          <div
            v-for="item in projects"
            :key="item.id"
            class="project-card"
            :class="{ active: item.id === selectedProjectId }"
            @click="selectProject(item.id)"
          >
            <div class="project-name">{{ item.name }}</div>
            <div class="project-course">项目组：{{ item.orgName }}</div>
          </div>
        </div>
      </div>

      <div class="panel">
        <div class="panel-title">项目说明</div>

        <div v-if="selectedProject" class="detail-box">
          <div class="detail-name">{{ selectedProject.name }}</div>
          <div class="detail-course">所属项目组：{{ selectedProject.orgName }}</div>
          <p class="detail-desc">{{ selectedProject.description }}</p>
        </div>

        <div v-else class="empty-box">
          暂无可用实验项目
        </div>
      </div>

      <div class="panel">
        <div class="panel-title">资源模板</div>

        <div class="template-list">
          <div
            v-for="item in templates"
            :key="item.id"
            class="template-card"
            :class="{ active: item.id === selectedTemplateId }"
            @click="selectTemplate(item.id)"
          >
            <div class="template-top">
              <div class="template-name">{{ item.name }}</div>
              <span class="template-tag">{{ item.type }}</span>
            </div>
            <div class="template-desc">{{ item.desc }}</div>
            <div class="template-meta">
              {{ item.cpu }} / {{ item.memory }} / {{ item.gpu }} / {{ item.storage }}
            </div>
          </div>
        </div>

        <button
          class="launch-btn"
          :disabled="!selectedProjectId || !selectedTemplateId"
          @click="launchEnvironment"
        >
          启动实验环境
        </button>
      </div>
    </section>
  </div>
</template>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.page-banner {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 20px;
}

.page-banner h2 {
  margin: 0 0 10px;
  font-size: 24px;
}

.page-banner p {
  margin: 0;
  color: #6b7280;
  line-height: 1.8;
}

.state-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 20px;
  color: #475569;
}

.state-card.error {
  color: #b91c1c;
  background: #fef2f2;
  border-color: #fecaca;
}

.layout-grid {
  display: grid;
  grid-template-columns: 1fr 1.2fr 1fr;
  gap: 16px;
}

.panel {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 18px;
}

.panel-title {
  font-size: 17px;
  font-weight: 700;
  margin-bottom: 16px;
}

.org-tip {
  margin-bottom: 12px;
  font-size: 13px;
  color: #6b7280;
}

.project-list,
.template-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.project-card,
.template-card {
  border: 1px solid #e5e7eb;
  border-radius: 14px;
  padding: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.project-card:hover,
.template-card:hover {
  border-color: #93c5fd;
}

.project-card.active,
.template-card.active {
  border-color: #2563eb;
  background: #eff6ff;
}

.project-name,
.template-name,
.detail-name {
  font-size: 15px;
  font-weight: 700;
  color: #111827;
}

.project-course,
.detail-course {
  margin-top: 6px;
  font-size: 13px;
  color: #6b7280;
}

.detail-box {
  background: #f8fafc;
  border-radius: 14px;
  padding: 16px;
  min-height: 220px;
}

.detail-desc {
  margin: 14px 0 0;
  color: #475569;
  line-height: 1.9;
}

.empty-box {
  background: #f8fafc;
  border-radius: 14px;
  padding: 16px;
  color: #6b7280;
}

.template-top {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
}

.template-tag {
  background: #dbeafe;
  color: #1d4ed8;
  border-radius: 999px;
  padding: 4px 10px;
  font-size: 12px;
  font-weight: 700;
}

.template-desc {
  margin-top: 10px;
  color: #475569;
  font-size: 13px;
  line-height: 1.7;
}

.template-meta {
  margin-top: 8px;
  color: #64748b;
  font-size: 12px;
  line-height: 1.7;
}

.launch-btn {
  margin-top: 18px;
  width: 100%;
  border: none;
  background: #2563eb;
  color: #fff;
  padding: 13px 16px;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
}

.launch-btn:hover:not(:disabled) {
  background: #1d4ed8;
}

.launch-btn:disabled {
  background: #93c5fd;
  cursor: not-allowed;
}

@media (max-width: 1200px) {
  .layout-grid {
    grid-template-columns: 1fr;
  }
}
</style>
