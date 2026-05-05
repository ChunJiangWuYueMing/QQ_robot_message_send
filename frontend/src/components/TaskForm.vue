<template>
  <el-form label-position="top" :model="form" class="task-form">
    <div class="grid-two">
      <el-form-item label="任务标题">
        <el-input v-model="form.title" maxlength="256" placeholder="例：周一回访提醒" />
      </el-form-item>

      <el-form-item label="计划发送时间">
        <el-input v-model="form.planned_at" type="datetime-local" />
      </el-form-item>
    </div>

    <div class="grid-two">
      <el-form-item label="执行策略">
        <el-select v-model="form.execution_policy">
          <el-option label="单次执行" value="once" />
          <el-option label="批量执行" value="batch" />
        </el-select>
      </el-form-item>

      <el-form-item label="任务来源">
        <el-select v-model="form.source">
          <el-option label="手动创建" value="manual" />
          <el-option label="文本解析" value="parsed_text" />
          <el-option label="图片解析" value="parsed_image" />
          <el-option label="聊天命令" value="chat_command" />
        </el-select>
      </el-form-item>
    </div>

    <el-form-item label="消息正文">
      <el-input
        v-model="form.message_content"
        type="textarea"
        :rows="5"
        placeholder="输入将发送到 QQ 的文本内容"
      />
    </el-form-item>

    <div class="grid-two">
      <el-form-item label="附件路径">
        <el-input v-model="form.attachment_path" placeholder="可选，本机图片路径" />
      </el-form-item>

      <el-form-item label="创建人">
        <el-input v-model="form.created_by" placeholder="默认 system / admin" />
      </el-form-item>
    </div>

    <div class="grid-two">
      <el-form-item label="解析请求 ID">
        <el-input v-model="form.parse_request_id" placeholder="来自 /parse/text 或 /parse/image" />
      </el-form-item>

      <el-form-item label="模板 ID">
        <el-input v-model="form.template_id" placeholder="可选，后续对接模板能力" />
      </el-form-item>
    </div>

    <el-form-item label="风险标记">
      <el-select v-model="riskFlags" multiple allow-create filterable default-first-option placeholder="回车添加">
        <el-option v-for="item in riskFlags" :key="item" :label="item" :value="item" />
      </el-select>
    </el-form-item>

    <el-form-item label="备注">
      <el-input v-model="form.notes" type="textarea" :rows="3" placeholder="审核提示、业务说明、发送上下文" />
    </el-form-item>

    <div class="section-heading">
      <h3>接收人</h3>
      <el-button plain @click="addRecipient">新增接收人</el-button>
    </div>

    <div v-for="(recipient, index) in form.recipients" :key="index" class="recipient-card">
      <div class="grid-three">
        <el-form-item label="contact_id">
          <el-input v-model="recipient.contact_id" placeholder="后端联系人 ID，可留空" />
        </el-form-item>
        <el-form-item label="QQ 昵称">
          <el-input v-model="recipient.qq_nickname" />
        </el-form-item>
        <el-form-item label="备注名">
          <el-input v-model="recipient.remark_name" />
        </el-form-item>
      </div>

      <div class="grid-three">
        <el-form-item label="唯一标识">
          <el-input v-model="recipient.unique_code" />
        </el-form-item>
        <el-form-item label="分组标签">
          <el-input v-model="recipient.group_tag" />
        </el-form-item>
        <el-form-item label="操作">
          <el-button type="danger" plain @click="removeRecipient(index)">移除</el-button>
        </el-form-item>
      </div>
    </div>

    <div class="form-switches">
      <el-switch v-model="form.audit_required" active-text="需要人工审核" inactive-text="免审核" />
    </div>

    <div class="form-actions">
      <el-button type="primary" @click="submit">创建任务</el-button>
      <el-button @click="$emit('reset')">重置</el-button>
    </div>
  </el-form>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  form: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(["submit", "reset"]);

const riskFlags = computed({
  get: () => props.form.risk_flags,
  set: (value) => {
    props.form.risk_flags = value;
  },
});

function addRecipient() {
  props.form.recipients.push({
    contact_id: "",
    qq_nickname: "",
    remark_name: "",
    unique_code: "",
    group_tag: "",
  });
}

function removeRecipient(index) {
  if (props.form.recipients.length === 1) {
    return;
  }
  props.form.recipients.splice(index, 1);
}

function submit() {
  emit("submit");
}
</script>
