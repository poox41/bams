<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '@/api/auth'

const router = useRouter()

const loading = ref(false)
const errorMessage = ref('')

const form = reactive({
  username: '',
  password: '',
})

const canSubmit = computed(() => {
  return !!form.username.trim() && !!form.password.trim() && !loading.value
})

async function handleLogin() {
  if (!canSubmit.value) return

  errorMessage.value = ''
  loading.value = true

  try {
    const result = await login({
      username: form.username.trim(),
      password: form.password,
    })

    if (result.role === 'admin') {
      await router.push('/admin/overview')
    } else {
      await router.push('/student/home')
    }
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : '登录失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

function handleKeydownEnter(event: KeyboardEvent) {
  if (event.key === 'Enter') {
    handleLogin()
  }
}
</script>

<template>
  <div class="login-page">
    <section class="left-panel">
      <span class="tag">校企共建 · 实验教学 · 虚拟仿真</span>

      <h1 class="title">
        产教融合实验教学与<br />
        虚拟仿真平台
      </h1>

      <p class="desc">
        面向行业企业共建实验室、实验教学软件开发与虚拟仿真实验项目建设，
        为学生、教师与管理人员提供统一的实验教学入口、资源调度能力与在线实验环境。
      </p>

      <div class="feature-cards">
        <div class="feature-card">
          <h3>实验项目统一入口</h3>
          <p>
            将实验课程、项目说明、资源模板与环境启动流程整合在一个系统中，
            降低使用门槛。
          </p>
        </div>

        <div class="feature-card">
          <h3>资源按需分配</h3>
          <p>
            平台预置 CPU / GPU 实验模板，自动完成资源申请与环境准备，
            避免学生手动配置底层参数。
          </p>
        </div>

        <div class="feature-card">
          <h3>支持虚拟仿真与在线实验</h3>
          <p>
            支持实验教学、在线开发、实验记录留存与后续虚拟仿真项目扩展，
            形成统一平台底座。
          </p>
        </div>
      </div>
    </section>

    <aside class="right-panel">
      <div class="login-box">
        <div class="brand">实验教学平台</div>
        <div class="sub">
          适用于学生实验、教师管理与平台运维
        </div>

        <div class="login-card">
          <div class="field">
            <label class="label">账号</label>
            <input
              v-model="form.username"
              class="input"
              type="text"
              placeholder="请输入用户名 / 学号"
              autocomplete="username"
              @keydown="handleKeydownEnter"
            />
          </div>

          <div class="field">
            <label class="label">密码</label>
            <input
              v-model="form.password"
              class="input"
              type="password"
              placeholder="请输入密码"
              autocomplete="current-password"
              @keydown="handleKeydownEnter"
            />
          </div>

          <button
            class="btn"
            :disabled="!canSubmit"
            @click="handleLogin"
          >
            {{ loading ? '登录中...' : '登录并进入平台' }}
          </button>

          <div v-if="errorMessage" class="error-tip">
            {{ errorMessage }}
          </div>

          <div class="tip">
            登录说明：<br />
            1. 系统会根据账号在当前课程空间中的角色自动判断进入学生端或管理端；<br />
            2. 学生账号默认进入学生端首页；<br />
            3. 教师账号默认进入管理后台。
          </div>
        </div>
      </div>
    </aside>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  background: linear-gradient(135deg, #eef4ff, #f7fbff);
  color: #1f2937;
}

.left-panel {
  flex: 1;
  padding: 56px 64px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.right-panel {
  width: 460px;
  background: #fff;
  box-shadow: -8px 0 30px rgba(15, 23, 42, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px;
}

.tag {
  display: inline-block;
  width: fit-content;
  padding: 6px 12px;
  border-radius: 999px;
  background: #dbeafe;
  color: #1d4ed8;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 20px;
}

.title {
  font-size: 40px;
  line-height: 1.15;
  font-weight: 800;
  margin: 0 0 16px;
  color: #111827;
}

.desc {
  font-size: 16px;
  line-height: 1.8;
  color: #4b5563;
  max-width: 720px;
}

.feature-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-top: 28px;
  max-width: 860px;
}

.feature-card {
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(10px);
  border: 1px solid #e5e7eb;
  border-radius: 20px;
  padding: 20px;
  box-shadow: 0 10px 24px rgba(148, 163, 184, 0.15);
}

.feature-card h3 {
  margin: 0 0 10px;
  font-size: 17px;
  color: #111827;
}

.feature-card p {
  margin: 0;
  color: #6b7280;
  line-height: 1.7;
  font-size: 14px;
}

.login-box {
  width: 100%;
  max-width: 360px;
}

.brand {
  font-size: 24px;
  font-weight: 800;
  margin-bottom: 10px;
  color: #111827;
}

.sub {
  color: #6b7280;
  margin-bottom: 26px;
  line-height: 1.7;
}

.login-card {
  border: 1px solid #e5e7eb;
  border-radius: 24px;
  padding: 26px;
}

.field {
  margin-bottom: 16px;
}

.label {
  display: block;
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #111827;
}

.input {
  width: 100%;
  padding: 13px 14px;
  border-radius: 14px;
  border: 1px solid #d1d5db;
  font-size: 14px;
  outline: none;
  background: #fff;
  transition: all 0.2s ease;
}

.input:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.1);
}

.btn {
  display: block;
  width: 100%;
  border: none;
  background: #2563eb;
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  padding: 14px 16px;
  border-radius: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn:hover:not(:disabled) {
  background: #1d4ed8;
}

.btn:disabled {
  background: #93c5fd;
  cursor: not-allowed;
}

.error-tip {
  margin-top: 14px;
  padding: 12px 14px;
  border-radius: 14px;
  background: #fef2f2;
  color: #b91c1c;
  font-size: 13px;
  line-height: 1.7;
  border: 1px solid #fecaca;
}

.tip {
  margin-top: 16px;
  padding: 14px;
  border-radius: 14px;
  background: #f8fafc;
  color: #475569;
  font-size: 13px;
  line-height: 1.8;
}

@media (max-width: 1100px) {
  .login-page {
    flex-direction: column;
  }

  .right-panel {
    width: 100%;
  }

  .feature-cards {
    grid-template-columns: 1fr;
  }

  .left-panel {
    padding: 40px 24px;
  }

  .title {
    font-size: 32px;
  }
}
</style>
