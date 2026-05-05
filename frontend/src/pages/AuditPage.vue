<template>
  <section class="page-stack">
    <section class="panel">
      <div class="panel-header">
        <div>
          <p class="panel-kicker">审核与风控</p>
          <h3>待审核任务池</h3>
        </div>
        <div class="inline-actions compact">
          <el-select v-model="filters.audit_status" placeholder="审核状态" clearable style="width: 160px">
            <el-option label="未提交" value="not_submitted" />
            <el-option label="待审核" value="pending" />
            <el-option label="已批准" value="approved" />
            <el-option label="已驳回" value="rejected" />
          </el-select>
          <el-button :loading="loading" @click="loadData">刷新</el-button>
        </div>
      </div>

      <el-table :data="tasks" size="small">
        <el-table-column prop="title" label="标题" min-width="180" />
        <el-table-column label="风险标记" min-width="180">
          <template #default="{ row }">
            <div class="risk-list">
              <el-tag v-for="item in row.risk_flags" :key="item" size="small" type="warning">{{ item }}</el-tag>
              <span v-if="!row.risk_flags?.length" class="muted">无</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="审核状态" width="120">
          <template #default="{ row }">
            <StatusTag :value="row.audit_status" />
          </template>
        </el-table-column>
        <el-table-column label="任务状态" width="120">
          <template #default="{ row }">
            <StatusTag :value="row.task_status" />
          </template>
        </el-table-column>
        <el-table-column label="计划时间" min-width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.planned_at) }}
          </template>
        </el-table-column>
        <el-table-column label="备注" min-width="220">
          <template #default="{ row }">
            {{ row.notes || "--" }}
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="260">
          <template #default="{ row }">
            <div class="inline-actions compact wrap">
              <el-button
                size="small"
                type="warning"
                :disabled="row.audit_status !== 'not_submitted'"
                @click="handleSubmitAudit(row)"
              >
                提交审核
              </el-button>
              <el-button
                size="small"
                type="success"
                :disabled="row.audit_status !== 'pending'"
                @click="handleApprove(row)"
              >
                审核通过
              </el-button>
              <el-button
                size="small"
                type="danger"
                :disabled="row.audit_status !== 'pending'"
                @click="handleReject(row)"
              >
                驳回
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </section>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";

import StatusTag from "../components/StatusTag.vue";
import { approveTask, listTasks, rejectTask, submitAudit } from "../api/tasks";
import { formatDateTime } from "../utils/format";

const loading = ref(false);
const tasks = ref([]);
const filters = reactive({
  audit_status: "pending",
});

async function loadData() {
  loading.value = true;
  try {
    const response = await listTasks({
      page: 1,
      page_size: 20,
      audit_status: filters.audit_status || undefined,
    });
    tasks.value = response.items;
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "审核任务加载失败");
  } finally {
    loading.value = false;
  }
}

async function handleSubmitAudit(task) {
  try {
    await submitAudit(task.id, { auditor: "admin", comment: "提交至审核中心" });
    ElMessage.success("已提交审核");
    await loadData();
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "提交审核失败");
  }
}

async function handleApprove(task) {
  try {
    await approveTask(task.id, { auditor: "admin", comment: "审核通过" });
    ElMessage.success("审核已通过");
    await loadData();
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "审核通过失败");
  }
}

async function handleReject(task) {
  try {
    const reason = await ElMessageBox.prompt("请输入驳回原因", "驳回任务", {
      confirmButtonText: "确认",
      cancelButtonText: "取消",
      inputPlaceholder: "例如：接收人信息不完整",
    });
    await rejectTask(task.id, { auditor: "admin", reason: reason.value });
    ElMessage.success("任务已驳回");
    await loadData();
  } catch (err) {
    if (err === "cancel") {
      return;
    }
    ElMessage.error(err?.response?.data?.detail || err?.message || "驳回失败");
  }
}

onMounted(loadData);
</script>
