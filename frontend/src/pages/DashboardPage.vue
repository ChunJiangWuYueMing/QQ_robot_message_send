<template>
  <section class="page-stack">
    <div class="hero-panel">
      <div>
        <p class="hero-kicker">端到端联调概览</p>
        <h3>围绕任务、审核、日志和导出能力的单页控制台</h3>
      </div>
      <div class="hero-actions">
        <el-button :loading="loading" @click="loadData">刷新数据</el-button>
        <el-button type="primary" @click="downloadLogs">导出发送日志</el-button>
        <el-button type="success" @click="downloadStats">导出统计报表</el-button>
      </div>
    </div>

    <el-alert
      v-if="error"
      type="error"
      :title="error"
      show-icon
      :closable="false"
    />

    <div class="stats-grid">
      <StatCard label="任务总数" :value="overview.total_tasks ?? '--'" hint="A 侧任务主表" />
      <StatCard label="日志总数" :value="overview.total_logs ?? '--'" hint="发送记录总量" />
      <StatCard label="成功率" :value="successRate" hint="按 send_logs 计算" />
      <StatCard label="覆盖联系人" :value="overview.reached_contact_count ?? '--'" hint="去重后触达数" />
    </div>

    <div class="grid-two-panels">
      <section class="panel">
        <div class="panel-header">
          <h3>任务状态分布</h3>
        </div>
        <div class="metric-list">
          <div v-for="(count, key) in overview.task_status_counts || {}" :key="key" class="metric-row">
            <StatusTag :value="key" />
            <strong>{{ count }}</strong>
          </div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-header">
          <h3>审核状态分布</h3>
        </div>
        <div class="metric-list">
          <div v-for="(count, key) in overview.audit_status_counts || {}" :key="key" class="metric-row">
            <StatusTag :value="key" />
            <strong>{{ count }}</strong>
          </div>
        </div>
      </section>
    </div>

    <div class="grid-two-panels">
      <section class="panel">
        <div class="panel-header">
          <h3>失败原因 Top</h3>
        </div>
        <el-empty v-if="!overview.failure_reasons?.length" description="暂无失败日志" />
        <div v-else class="metric-list">
          <div v-for="item in overview.failure_reasons" :key="item.reason" class="metric-row failure-row">
            <span>{{ item.reason }}</span>
            <strong>{{ item.count }}</strong>
          </div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-header">
          <h3>最近任务</h3>
        </div>
        <el-table :data="recentTasks" size="small">
          <el-table-column prop="title" label="标题" min-width="180" />
          <el-table-column label="任务状态" width="120">
            <template #default="{ row }">
              <StatusTag :value="row.task_status" />
            </template>
          </el-table-column>
          <el-table-column label="审核状态" width="120">
            <template #default="{ row }">
              <StatusTag :value="row.audit_status" />
            </template>
          </el-table-column>
          <el-table-column prop="planned_at" label="计划时间" min-width="180">
            <template #default="{ row }">
              {{ formatDateTime(row.planned_at) }}
            </template>
          </el-table-column>
        </el-table>
      </section>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { ElMessage } from "element-plus";

import StatCard from "../components/StatCard.vue";
import StatusTag from "../components/StatusTag.vue";
import { exportSendLogs, exportStats } from "../api/export";
import { getStatsOverview } from "../api/stats";
import { listTasks } from "../api/tasks";
import { formatDateTime, formatPercent } from "../utils/format";

const overview = ref({});
const recentTasks = ref([]);
const loading = ref(false);
const error = ref("");

const successRate = computed(() => formatPercent(overview.value.success_rate));

async function loadData() {
  loading.value = true;
  error.value = "";
  try {
    const [statsData, tasksData] = await Promise.all([
      getStatsOverview(),
      listTasks({ page: 1, page_size: 6 }),
    ]);
    overview.value = statsData;
    recentTasks.value = tasksData.items;
  } catch (err) {
    error.value = err?.response?.data?.detail || err?.message || "无法读取后端统计信息";
  } finally {
    loading.value = false;
  }
}

async function downloadLogs() {
  try {
    await exportSendLogs();
    ElMessage.success("日志导出已开始");
  } catch (err) {
    ElMessage.error(err?.message || "日志导出失败");
  }
}

async function downloadStats() {
  try {
    await exportStats();
    ElMessage.success("统计报表导出已开始");
  } catch (err) {
    ElMessage.error(err?.message || "统计导出失败");
  }
}

onMounted(loadData);
</script>
