<template>
  <section class="page-stack">
    <section class="panel">
      <div class="panel-header">
        <div>
          <p class="panel-kicker">发送记录 / 执行回溯</p>
          <h3>按状态、联系人和时间筛选</h3>
        </div>
        <div class="inline-actions compact wrap">
          <el-select v-model="filters.status" clearable placeholder="日志状态" style="width: 140px">
            <el-option label="成功" value="success" />
            <el-option label="失败" value="failed" />
            <el-option label="跳过" value="skipped" />
            <el-option label="重试中" value="retrying" />
          </el-select>
          <el-input v-model="filters.contact_id" placeholder="contact_id" style="width: 180px" />
          <el-input v-model="filters.start_at" type="datetime-local" style="width: 210px" />
          <el-input v-model="filters.end_at" type="datetime-local" style="width: 210px" />
          <el-button :loading="loading" @click="loadData">查询</el-button>
          <el-button type="primary" @click="download">导出当前范围</el-button>
        </div>
      </div>

      <el-table :data="logs" size="small">
        <el-table-column prop="task_id" label="任务 ID" min-width="200" />
        <el-table-column prop="contact_id" label="联系人 ID" min-width="180" />
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <StatusTag :value="row.status" />
          </template>
        </el-table-column>
        <el-table-column prop="attempt_no" label="尝试次数" width="100" />
        <el-table-column label="执行时间" min-width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.executed_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="duration_ms" label="耗时(ms)" width="110" />
        <el-table-column prop="evidence_path" label="证据路径" min-width="180" />
        <el-table-column prop="error_message" label="错误信息" min-width="220" />
      </el-table>
    </section>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";

import StatusTag from "../components/StatusTag.vue";
import { exportSendLogs } from "../api/export";
import { listLogs } from "../api/logs";
import { formatDateTime } from "../utils/format";

const logs = ref([]);
const loading = ref(false);

const filters = reactive({
  status: "",
  contact_id: "",
  start_at: "",
  end_at: "",
  page: 1,
  page_size: 20,
});

async function loadData() {
  loading.value = true;
  try {
    const response = await listLogs({
      ...filters,
      start_at: filters.start_at ? new Date(filters.start_at).toISOString() : undefined,
      end_at: filters.end_at ? new Date(filters.end_at).toISOString() : undefined,
    });
    logs.value = response.items;
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "发送日志加载失败");
  } finally {
    loading.value = false;
  }
}

async function download() {
  try {
    await exportSendLogs({
      start_at: filters.start_at ? new Date(filters.start_at).toISOString() : undefined,
      end_at: filters.end_at ? new Date(filters.end_at).toISOString() : undefined,
    });
    ElMessage.success("导出已开始");
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "导出失败");
  }
}

onMounted(loadData);
</script>
