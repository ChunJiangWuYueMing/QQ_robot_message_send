<template>
  <section class="page-stack">
    <section class="panel">
      <div class="panel-header">
        <div>
          <p class="panel-kicker">联系人管理</p>
          <h3>后端联系人名单</h3>
        </div>
        <div class="inline-actions compact wrap">
          <el-select v-model="filters.enabled" clearable placeholder="启用状态" style="width: 140px">
            <el-option label="启用" :value="true" />
            <el-option label="停用" :value="false" />
          </el-select>
          <el-input v-model="filters.group_tag" placeholder="分组标签" style="width: 160px" />
          <el-input v-model="filters.q" placeholder="昵称 / 备注 / 唯一标识搜索" style="width: 220px" />
          <el-button :loading="store.loading" @click="loadContacts">刷新</el-button>
        </div>
      </div>

      <div class="grid-two-panels">
        <el-form label-position="top" :model="draft" class="panel">
          <h3>新增 / 编辑联系人</h3>
          <el-form-item label="QQ 昵称">
            <el-input v-model="draft.qq_nickname" />
          </el-form-item>
          <el-form-item label="备注名">
            <el-input v-model="draft.remark_name" />
          </el-form-item>
          <el-form-item label="唯一标识">
            <el-input v-model="draft.unique_code" />
          </el-form-item>
          <el-form-item label="分组标签">
            <el-input v-model="draft.group_tag" />
          </el-form-item>
          <el-switch v-model="draft.enabled" active-text="启用" inactive-text="停用" />
          <div class="form-actions">
            <el-button type="primary" @click="save">{{ draft.id ? "更新联系人" : "保存联系人" }}</el-button>
            <el-button @click="reset">重置</el-button>
          </div>
        </el-form>

        <section class="panel">
          <h3>联系人列表</h3>
          <el-table :data="store.items" size="small">
            <el-table-column prop="qq_nickname" label="QQ 昵称" min-width="120" />
            <el-table-column prop="remark_name" label="备注名" min-width="120" />
            <el-table-column prop="unique_code" label="唯一标识" min-width="120" />
            <el-table-column prop="group_tag" label="分组" min-width="100" />
            <el-table-column label="启用" width="80">
              <template #default="{ row }">
                <el-tag :type="row.enabled ? 'success' : 'info'">{{ row.enabled ? "是" : "否" }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" min-width="160">
              <template #default="{ row }">
                <div class="inline-actions compact">
                  <el-button size="small" @click="edit(row)">编辑</el-button>
                  <el-button size="small" type="danger" @click="remove(row.id)">删除</el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </section>
      </div>
    </section>
  </section>
</template>

<script setup>
import { onMounted, reactive } from "vue";
import { ElMessage } from "element-plus";

import { useContactsStore } from "../stores/contacts";

const store = useContactsStore();
const filters = reactive({
  enabled: "",
  group_tag: "",
  q: "",
});

function createDraft() {
  return {
    id: "",
    qq_nickname: "",
    remark_name: "",
    unique_code: "",
    group_tag: "",
    enabled: true,
  };
}

const draft = reactive(createDraft());

function reset() {
  Object.assign(draft, createDraft());
}

function edit(contact) {
  Object.assign(draft, contact);
}

async function save() {
  await store.save(draft);
  ElMessage.success(draft.id ? "联系人已更新" : "联系人已创建");
  reset();
}

async function remove(contactId) {
  await store.remove(contactId);
  ElMessage.success("联系人已删除");
  reset();
}

async function loadContacts() {
  await store.refresh({
    enabled: filters.enabled === "" ? undefined : filters.enabled,
    group_tag: filters.group_tag || undefined,
    q: filters.q || undefined,
  });
}

onMounted(loadContacts);
</script>
