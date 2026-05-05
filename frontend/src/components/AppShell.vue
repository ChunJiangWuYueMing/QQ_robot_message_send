<template>
  <div class="shell">
    <aside class="shell-aside">
      <div class="brand-panel">
        <p class="brand-kicker">Windows / QQ / Scheduler</p>
        <h1>QQ 消息调度台</h1>
        <p class="brand-copy">围绕执行者A已交付 API 构建的管理端与联调面板。</p>
      </div>

      <nav class="nav-list">
        <RouterLink
          v-for="item in routes"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          active-class="is-active"
        >
          <span>{{ item.meta.title }}</span>
        </RouterLink>
      </nav>

      <section class="aside-note">
        <p>接口地址</p>
        <strong>{{ authStore.apiBasePath }}</strong>
        <span>默认 Basic Auth: {{ authStore.username }}</span>
      </section>
    </aside>

    <main class="shell-main">
      <header class="topbar">
        <div>
          <p class="topbar-kicker">响应式 Web 管理端</p>
          <h2>{{ route.meta.title }}</h2>
        </div>
        <RouterLink to="/settings" class="settings-link">连接与运行配置</RouterLink>
      </header>

      <RouterView />
    </main>

    <nav class="mobile-nav">
      <RouterLink
        v-for="item in routes"
        :key="item.path"
        :to="item.path"
        class="mobile-nav-item"
        active-class="is-active"
      >
        {{ item.meta.shortTitle || item.meta.title }}
      </RouterLink>
    </nav>
  </div>
</template>

<script setup>
import { RouterLink, RouterView, useRoute } from "vue-router";

import { useAuthStore } from "../stores/auth";

const route = useRoute();
const authStore = useAuthStore();

const routes = [
  { path: "/dashboard", meta: { title: "统计总览", shortTitle: "总览" } },
  { path: "/tasks", meta: { title: "任务创建", shortTitle: "任务" } },
  { path: "/audit", meta: { title: "审核中心", shortTitle: "审核" } },
  { path: "/logs", meta: { title: "发送记录", shortTitle: "记录" } },
  { path: "/contacts", meta: { title: "联系人管理", shortTitle: "联系人" } },
  { path: "/settings", meta: { title: "系统设置", shortTitle: "设置" } },
];
</script>
