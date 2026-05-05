import { createRouter, createWebHashHistory } from "vue-router";

import DashboardPage from "../pages/DashboardPage.vue";
import TaskCreatePage from "../pages/TaskCreatePage.vue";
import AuditPage from "../pages/AuditPage.vue";
import LogsPage from "../pages/LogsPage.vue";
import ContactsPage from "../pages/ContactsPage.vue";
import SettingsPage from "../pages/SettingsPage.vue";

const routes = [
  { path: "/", redirect: "/dashboard" },
  { path: "/dashboard", name: "dashboard", component: DashboardPage, meta: { title: "统计总览" } },
  { path: "/tasks", name: "tasks", component: TaskCreatePage, meta: { title: "任务创建" } },
  { path: "/audit", name: "audit", component: AuditPage, meta: { title: "审核中心" } },
  { path: "/logs", name: "logs", component: LogsPage, meta: { title: "发送记录" } },
  { path: "/contacts", name: "contacts", component: ContactsPage, meta: { title: "联系人管理" } },
  { path: "/settings", name: "settings", component: SettingsPage, meta: { title: "系统设置" } },
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

export default router;
