<template>
  <section class="page-stack">
    <div class="grid-two-panels">
      <section class="panel">
        <div class="panel-header">
          <div>
            <p class="panel-kicker">OCR / LLM 草稿入口</p>
            <h3>文本或图片生成待审核任务草稿</h3>
          </div>
        </div>

        <el-tabs>
          <el-tab-pane label="文本解析">
            <el-input
              v-model="parseTextPayload.text"
              type="textarea"
              :rows="8"
              placeholder="粘贴聊天记录、工作安排或图片识别后的文本"
            />
            <div class="inline-actions">
              <el-input v-model="parseTextPayload.created_by" placeholder="创建人" />
              <el-button type="primary" :loading="parseLoading" @click="handleParseText">生成草稿</el-button>
            </div>
          </el-tab-pane>

          <el-tab-pane label="图片解析">
            <el-upload :auto-upload="false" :show-file-list="true" :limit="1" :on-change="handleImageChange">
              <template #trigger>
                <el-button>选择截图或海报</el-button>
              </template>
            </el-upload>
            <div class="inline-actions">
              <span class="muted">通过 `/api/parse/image` 上传单张图片生成草稿</span>
              <el-button type="primary" :disabled="!selectedFile" :loading="parseLoading" @click="handleParseImage">
                上传并解析
              </el-button>
            </div>
          </el-tab-pane>
        </el-tabs>

        <el-alert
          v-if="parseResult"
          type="warning"
          show-icon
          :closable="false"
          :title="`解析完成，置信度 ${Math.round(parseResult.confidence_score * 100)}%，${parseResult.needs_attention ? '需要重点审核' : '可进入常规审核'}`"
        />

        <div v-if="parseResult?.draft" class="draft-summary">
          <p><strong>草稿标题：</strong>{{ parseResult.draft.title }}</p>
          <p><strong>风险标记：</strong>{{ parseResult.draft.risk_flags.join("、") || "无" }}</p>
          <p><strong>解析提醒：</strong>{{ parseResult.draft.warnings.join("、") || "无" }}</p>
        </div>
      </section>

      <section class="panel">
        <div class="panel-header">
          <div>
            <p class="panel-kicker">人工创建 / 修订</p>
            <h3>任务表单</h3>
          </div>
        </div>
        <TaskForm :form="form" @submit="handleCreateTask" @reset="resetForm" />
      </section>
    </div>

    <section class="panel">
      <div class="panel-header">
        <div>
          <p class="panel-kicker">联调任务池</p>
          <h3>最近创建任务</h3>
        </div>
        <el-button :loading="taskLoading" @click="loadTasks">刷新</el-button>
      </div>

      <el-table :data="tasks" size="small">
        <el-table-column prop="title" label="标题" min-width="160" />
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
        <el-table-column label="计划时间" min-width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.planned_at) }}
          </template>
        </el-table-column>
        <el-table-column label="接收人数" width="100">
          <template #default="{ row }">
            {{ row.recipients?.length || 0 }}
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="200">
          <template #default="{ row }">
            <div class="inline-actions compact">
              <el-button size="small" @click="fillFromTask(row)">回填</el-button>
              <el-button size="small" type="warning" @click="sendToAudit(row)">提交审核</el-button>
              <el-button size="small" type="success" @click="runNow(row)">立即执行</el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </section>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";

import TaskForm from "../components/TaskForm.vue";
import StatusTag from "../components/StatusTag.vue";
import { parseImage, parseText } from "../api/parse";
import { createTask, executeTaskNow, listTasks, submitAudit } from "../api/tasks";
import { formatDateTime, toDateTimeLocalInput } from "../utils/format";

const parseLoading = ref(false);
const taskLoading = ref(false);
const selectedFile = ref(null);
const parseResult = ref(null);
const tasks = ref([]);

const parseTextPayload = reactive({
  text: "",
  created_by: "admin",
});

function createDefaultForm() {
  return {
    title: "",
    message_content: "",
    planned_at: toDateTimeLocalInput(),
    recipients: [
      {
        contact_id: "",
        qq_nickname: "",
        remark_name: "",
        unique_code: "",
        group_tag: "",
      },
    ],
    attachment_path: "",
    execution_policy: "once",
    source: "manual",
    template_id: "",
    parse_request_id: "",
    notes: "",
    audit_required: true,
    risk_flags: [],
    created_by: "admin",
  };
}

const form = reactive(createDefaultForm());

function resetForm() {
  Object.assign(form, createDefaultForm());
}

function normalizePayload() {
  return {
    ...form,
    planned_at: new Date(form.planned_at).toISOString(),
    recipients: form.recipients.map((item) => ({
      contact_id: item.contact_id || null,
      qq_nickname: item.qq_nickname || null,
      remark_name: item.remark_name || null,
      unique_code: item.unique_code || null,
      group_tag: item.group_tag || null,
    })),
    attachment_path: form.attachment_path || null,
    template_id: form.template_id || null,
    parse_request_id: form.parse_request_id || null,
    notes: form.notes || null,
    created_by: form.created_by || "admin",
  };
}

function applyDraft(result, source) {
  parseResult.value = result;
  form.title = result.draft.title;
  form.message_content = result.draft.message_content;
  form.planned_at = result.draft.planned_at ? toDateTimeLocalInput(result.draft.planned_at) : form.planned_at;
  form.recipients = result.draft.recipients.length
    ? result.draft.recipients.map((item) => ({
        contact_id: "",
        qq_nickname: item.qq_nickname || "",
        remark_name: item.remark_name || "",
        unique_code: item.unique_code || "",
        group_tag: "",
      }))
    : form.recipients;
  form.risk_flags = [...result.draft.risk_flags];
  form.source = source;
  form.parse_request_id = result.parse_request_id;
  form.audit_required = true;
}

async function handleParseText() {
  parseLoading.value = true;
  try {
    const result = await parseText(parseTextPayload);
    applyDraft(result, "parsed_text");
    ElMessage.success("文本解析完成，已回填任务表单");
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "文本解析失败");
  } finally {
    parseLoading.value = false;
  }
}

function handleImageChange(file) {
  selectedFile.value = file.raw;
}

async function handleParseImage() {
  if (!selectedFile.value) {
    return;
  }
  parseLoading.value = true;
  try {
    const result = await parseImage(selectedFile.value);
    applyDraft(result, "parsed_image");
    ElMessage.success("图片解析完成，已回填任务表单");
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "图片解析失败");
  } finally {
    parseLoading.value = false;
  }
}

async function handleCreateTask() {
  try {
    await createTask(normalizePayload());
    ElMessage.success("任务创建成功");
    await loadTasks();
    resetForm();
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "任务创建失败");
  }
}

async function loadTasks() {
  taskLoading.value = true;
  try {
    const response = await listTasks({ page: 1, page_size: 8 });
    tasks.value = response.items;
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "任务列表加载失败");
  } finally {
    taskLoading.value = false;
  }
}

function fillFromTask(task) {
  form.title = task.title;
  form.message_content = task.message_content;
  form.attachment_path = task.attachment_path || "";
  form.planned_at = toDateTimeLocalInput(task.planned_at);
  form.execution_policy = task.execution_policy;
  form.source = task.source;
  form.notes = task.notes || "";
  form.audit_required = task.audit_required;
  form.risk_flags = [...task.risk_flags];
  form.created_by = task.created_by;
  form.recipients = task.recipients.map((item) => ({
    contact_id: item.contact_id,
    qq_nickname: item.recipient_name_snapshot,
    remark_name: "",
    unique_code: "",
    group_tag: "",
  }));
  ElMessage.info("已将任务内容回填到表单");
}

async function sendToAudit(task) {
  try {
    await submitAudit(task.id, { auditor: "admin", comment: "由任务创建页提交审核" });
    ElMessage.success("已提交审核");
    await loadTasks();
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "提交审核失败");
  }
}

async function runNow(task) {
  try {
    await executeTaskNow(task.id);
    ElMessage.success("已触发立即执行");
    await loadTasks();
  } catch (err) {
    ElMessage.error(err?.response?.data?.detail || err?.message || "立即执行失败");
  }
}

onMounted(loadTasks);
</script>
