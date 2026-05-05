<template>
  <el-tag :type="tagType" effect="dark" round>{{ label }}</el-tag>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  value: {
    type: String,
    required: true,
  },
});

const labels = {
  draft: "草稿",
  pending_audit: "待审核",
  approved: "已批准",
  scheduled: "已调度",
  running: "执行中",
  succeeded: "成功",
  failed: "失败",
  rejected: "已驳回",
  cancelled: "已取消",
  not_submitted: "未提交",
  pending: "待处理",
  waived: "免审",
  success: "成功",
  skipped: "跳过",
  retrying: "重试中",
  completed: "已完成",
};

const colorMap = {
  draft: "info",
  pending_audit: "warning",
  approved: "success",
  scheduled: "primary",
  running: "warning",
  succeeded: "success",
  failed: "danger",
  rejected: "danger",
  cancelled: "info",
  not_submitted: "info",
  pending: "warning",
  waived: "success",
  success: "success",
  skipped: "info",
  retrying: "warning",
  completed: "success",
};

const label = computed(() => labels[props.value] || props.value);
const tagType = computed(() => colorMap[props.value] || "info");
</script>
