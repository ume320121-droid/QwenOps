
<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { RouterView, useRoute, useRouter } from 'vue-router'
import { Menu } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const drawerVisible = ref(false)
const windowWidth = ref(window.innerWidth)

const isMobile = computed(() => windowWidth.value <= 768)
const sidebarWidth = computed(() =>
  windowWidth.value <= 1024 ? '180px' : '220px',
)

function handleResize() {
  windowWidth.value = window.innerWidth

  if (!isMobile.value) {
    drawerVisible.value = false
  }
}

const menuItems = [
  { title: '系统监控', path: '/' },
  { title: '历史趋势', path: '/history' },
  { title: 'AI 诊断', path: '/diagnosis' },
]

function navigate(path: string) {
  router.push(path)
  drawerVisible.value = false
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>


<template>
  <el-container class="app-container">
    <!-- 桌面端侧边栏 -->
    <el-aside
      v-if="!isMobile"
      :width="sidebarWidth"
      class="sidebar"
    >
      <div class="logo">
        <h2>QwenOps</h2>
        <span>AI 运维诊断平台</span>
      </div>

      <el-menu
        :default-active="route.path"
        background-color="#172033"
        text-color="#cbd5e1"
        active-text-color="#ffffff"
        @select="navigate"
      >
        <el-menu-item
          v-for="item in menuItems"
          :key="item.path"
          :index="item.path"
        >
          {{ item.title }}
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container class="content-container">
      <el-header class="topbar">
        <div class="topbar-left">
          <!-- 手机端菜单按钮 -->
          <el-button
            v-if="isMobile"
            circle
            text
            @click="drawerVisible = true"
          >
            <el-icon><Menu /></el-icon>
          </el-button>

          <span>QwenOps 运维管理中心</span>
        </div>

        <el-tag type="success">开发环境</el-tag>
      </el-header>

      <el-main class="main-content">
        <RouterView />
      </el-main>
    </el-container>

    <!-- 手机端抽屉菜单 -->
    <el-drawer
      v-model="drawerVisible"
      direction="ltr"
      size="240px"
      :with-header="false"
    >
      <div class="mobile-logo">
        <h2>QwenOps</h2>
        <span>AI 运维诊断平台</span>
      </div>

      <el-menu
        :default-active="route.path"
        background-color="#172033"
        text-color="#cbd5e1"
        active-text-color="#ffffff"
        @select="navigate"
      >
        <el-menu-item
          v-for="item in menuItems"
          :key="item.path"
          :index="item.path"
        >
          {{ item.title }}
        </el-menu-item>
      </el-menu>
    </el-drawer>
  </el-container>
</template>

<style scoped>
.app-container {
  min-height: 100vh;
  width: 100%;
}

.sidebar {
  flex-shrink: 0;
  background-color: #172033;
}

.logo,
.mobile-logo {
  height: 90px;
  padding: 20px;
  color: white;
}

.logo h2,
.mobile-logo h2 {
  margin: 0 0 8px;
  font-size: 22px;
}

.logo span,
.mobile-logo span {
  color: #94a3b8;
  font-size: 12px;
}

.content-container {
  min-width: 0;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  background-color: white;
  border-bottom: 1px solid #e5e7eb;
}

.topbar-left {
  display: flex;
  align-items: center;
  min-width: 0;
  gap: 8px;
}

.main-content {
  min-width: 0;
  background-color: #f5f7fa;
  padding: 24px;
  overflow-x: hidden;
}

@media (max-width: 768px) {
  .topbar {
    padding: 0 12px;
  }

  .topbar-left span {
    font-size: 14px;
  }

  .main-content {
    padding: 12px;
  }
}
</style>
