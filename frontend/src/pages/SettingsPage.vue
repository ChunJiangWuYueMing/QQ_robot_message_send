<template>
  <section class="page-stack">
    <div class="grid-two-panels">
      <section class="panel">
        <div class="panel-header">
          <div>
            <p class="panel-kicker">后端连接配置</p>
            <h3>Basic Auth 与 API 前缀</h3>
          </div>
        </div>

        <el-form label-position="top" :model="authForm">
          <el-form-item label="后端地址">
            <el-input v-model="authForm.apiBaseUrl" placeholder="http://127.0.0.1:8000" />
          </el-form-item>
          <el-form-item label="API 前缀">
            <el-input v-model="authForm.apiPrefix" placeholder="/api" />
          </el-form-item>
          <div class="grid-two">
            <el-form-item label="用户名">
              <el-input v-model="authForm.username" />
            </el-form-item>
            <el-form-item label="密码">
              <el-input v-model="authForm.password" show-password />
            </el-form-item>
          </div>
          <div class="form-actions">
            <el-button type="primary" @click="saveAuth">保存连接配置</el-button>
            <el-button @click="resetAuth">恢复默认</el-button>
          </div>
        </el-form>
      </section>

      <section class="panel">
        <div class="panel-header">
          <div>
            <p class="panel-kicker">系统配置</p>
            <h3>后端持久化设置</h3>
          </div>
        </div>

        <el-form v-if="settingsStore.item" label-position="top" :model="settingsStore.item">
          <div class="grid-two">
            <el-form-item label="LLM API Base">
              <el-input v-model="settingsStore.item.llm_api_base" />
            </el-form-item>
            <el-form-item label="LLM Model">
              <el-input v-model="settingsStore.item.llm_model" />
            </el-form-item>
          </div>
          <div class="grid-two">
            <el-form-item label="OCR Provider">
              <el-input v-model="settingsStore.item.ocr_provider" />
            </el-form-item>
            <el-form-item label="自动化模式">
              <el-select v-model="settingsStore.item.automation_mode">
                <el-option label="stub（安全占位）" value="stub" />
                <el-option label="desktop_automation（真实桌面自动化）" value="desktop_automation" />
              </el-select>
            </el-form-item>
          </div>
          <div class="grid-two">
            <el-form-item label="静默时段">
              <div class="grid-two">
                <el-input-number v-model="settingsStore.item.quiet_hours.start" :min="0" :max="23" />
                <el-input-number v-model="settingsStore.item.quiet_hours.end" :min="0" :max="23" />
              </div>
            </el-form-item>
            <el-form-item label="命令白名单">
              <el-select
                v-model="settingsStore.item.command_whitelist"
                multiple
                allow-create
                filterable
                default-first-option
                placeholder="输入后回车添加"
              >
                <el-option
                  v-for="item in settingsStore.item.command_whitelist"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </el-form-item>
          </div>
          <el-form-item label="QQ 适配器导入路径">
            <el-input v-model="settingsStore.item.qq_adapter_import_path" placeholder="automation.qq_client_probe.adapter:create_adapter" />
          </el-form-item>
          <el-form-item label="聊天命令前缀预留">
            <el-input v-model="settingsStore.item.command_prefix" />
          </el-form-item>
          <el-switch
            v-model="settingsStore.item.safety_double_check"
            active-text="发送前双重校验"
            inactive-text="关闭双重校验"
          />
          <div class="form-actions">
            <el-button type="primary" :loading="settingsStore.loading" @click="saveSettings">保存后端设置</el-button>
          </div>
        </el-form>
      </section>
    </div>

    <section class="panel">
      <div class="panel-header">
        <div>
          <p class="panel-kicker">二期扩展控制入口预留</p>
          <h3>聊天命令协议建议</h3>
        </div>
      </div>

      <div class="protocol-grid">
        <article class="protocol-card">
          <strong>/qqbot task create</strong>
          <p>从聊天指令创建一条待审核任务，不直接进入发送。</p>
        </article>
        <article class="protocol-card">
          <strong>/qqbot task approve &lt;task_id&gt;</strong>
          <p>仅白名单管理员可执行，映射到后端审核通过接口。</p>
        </article>
        <article class="protocol-card">
          <strong>/qqbot stats today</strong>
          <p>读取统计总览，返回今日任务量、成功率与失败原因摘要。</p>
        </article>
      </div>
    </section>
  </section>
</template>

<script setup>
import { onMounted, reactive } from "vue";
import { ElMessage } from "element-plus";

import { useAuthStore } from "../stores/auth";
import { useSettingsStore } from "../stores/settings";

const authStore = useAuthStore();
const settingsStore = useSettingsStore();

const authForm = reactive({
  apiBaseUrl: authStore.apiBaseUrl,
  apiPrefix: authStore.apiPrefix,
  username: authStore.username,
  password: authStore.password,
});

function saveAuth() {
  authStore.updateConfig(authForm);
  ElMessage.success("连接配置已保存");
}

function resetAuth() {
  authStore.resetConfig();
  Object.assign(authForm, {
    apiBaseUrl: authStore.apiBaseUrl,
    apiPrefix: authStore.apiPrefix,
    username: authStore.username,
    password: authStore.password,
  });
}

async function saveSettings() {
  await settingsStore.save(settingsStore.item);
  ElMessage.success("系统配置已保存");
}

onMounted(() => settingsStore.refresh());
</script>
