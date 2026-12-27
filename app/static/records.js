"use strict";

const employeeField = { key: "employee_id", label: "الموظف", type: "employee" };
const notesField = { key: "notes", label: "ملاحظات", type: "textarea", optional: true, maxLength: 4000 };
const recordModules = [
  {
    key: "leaves", label: "الإجازات", description: "إدارة طلبات إجازات الموظفين.",
    fields: [
      employeeField,
      { key: "leave_type", label: "نوع الإجازة", options: ["سنوية", "مرضية", "اضطرارية", "زمنية"] },
      { key: "start_date", label: "تاريخ البداية", type: "date" },
      { key: "end_date", label: "تاريخ النهاية", type: "date" },
      { key: "days_count", label: "عدد الأيام", type: "number", min: "0.01", max: "999999.99", step: "0.01" },
      { key: "status", label: "الحالة", options: ["قيد الانتظار", "موافق عليها", "مرفوضة"] },
      notesField,
    ],
  },
  {
    key: "attendance", label: "الحضور والانصراف", description: "متابعة سجلات حضور الموظفين وانصرافهم.",
    fields: [
      employeeField,
      { key: "work_date", label: "تاريخ العمل", type: "date" },
      { key: "check_in", label: "وقت الحضور", type: "time", step: "1" },
      { key: "check_out", label: "وقت الانصراف", type: "time", step: "1", optional: true },
      { key: "status", label: "الحالة", options: ["حاضر", "متأخر", "غائب", "إجازة"] },
      notesField,
    ],
  },
  {
    key: "educations", label: "التحصيل الدراسي", description: "توثيق مؤهلات الموظفين العلمية.",
    fields: [
      employeeField,
      { key: "degree", label: "المؤهل", options: ["بكالوريوس", "ماجستير", "دكتوراه", "دبلوم", "أخرى"] },
      { key: "major", label: "التخصص" },
      { key: "university", label: "الجامعة" },
      { key: "graduation_year", label: "سنة التخرج", type: "number", min: "1", max: "9999", step: "1" },
      { key: "country", label: "الدولة" },
    ],
  },
  {
    key: "projects", label: "المشاريع", description: "متابعة المشاريع المرتبطة بالموظفين.",
    fields: [
      employeeField,
      { key: "title", label: "عنوان المشروع" },
      { key: "description", label: "الوصف", type: "textarea", maxLength: 4000 },
      { key: "start_date", label: "تاريخ البداية", type: "date" },
      { key: "end_date", label: "تاريخ النهاية", type: "date", optional: true },
      { key: "status", label: "الحالة", options: ["قيد التنفيذ", "مكتمل", "متوقف"] },
    ],
  },
  {
    key: "activities", label: "النشاطات", description: "توثيق نشاطات الموظفين وإنجازاتهم.",
    fields: [
      employeeField,
      { key: "activity_type", label: "نوع النشاط", options: ["دورة تدريبية", "ورشة عمل", "مؤتمر", "كتاب شكر", "أخرى"] },
      { key: "title", label: "عنوان النشاط" },
      { key: "activity_date", label: "تاريخ النشاط", type: "date" },
      { key: "location", label: "الموقع" },
      notesField,
    ],
  },
];

const recordDialog = $("#record-dialog");
const recordForm = $("#record-form");
const recordFields = $("#record-fields");
let activeModule = null;
let editingRecordId = null;

function moduleElement(module, role) {
  return module.section.querySelector(`[data-role="${role}"]`);
}

function employeeLabel(id) {
  const employee = (state.employees || []).find((item) => item.id === id);
  return employee ? `${employee.full_name_ar} (${employee.employee_code})` : `#${id}`;
}

function formatRecordValue(field, record) {
  const value = record[field.key];
  if (value === null || value === undefined || value === "") return "—";
  if (field.type === "employee") return employeeLabel(value);
  return String(value);
}

function updateRecordControls(module) {
  const ready = state.employees !== null && state.employees.length > 0;
  moduleElement(module, "add").disabled = module.records === null || !ready;
  const hint = moduleElement(module, "hint");
  hint.hidden = module.records === null || ready;
  if (!hint.hidden) {
    hint.textContent = state.employees === null
      ? "تعذر تحميل الموظفين. يرجى تحديث الصفحة."
      : "أضف موظفاً أولاً لتتمكن من إضافة سجل.";
  }
}

function renderRecordModule(module) {
  updateRecordControls(module);
  if (module.records === null) return;
  const rows = moduleElement(module, "rows");
  rows.replaceChildren();
  $(`#${module.key}-count`).textContent = numberFormat.format(module.records.length);
  const search = moduleElement(module, "search").value.trim().toLocaleLowerCase("ar");
  const filtered = module.records.filter((record) =>
    module.fields.some((field) => formatRecordValue(field, record).toLocaleLowerCase("ar").includes(search))
  );
  for (const record of filtered) {
    const row = node("tr");
    for (const field of module.fields) {
      const value = formatRecordValue(field, record);
      const cell = node("td", "record-cell", value);
      cell.title = value;
      row.append(cell);
    }
    const created = String(record.created_at).replace("T", " ").slice(0, 16);
    row.append(node("td", "", created));
    const actions = node("td");
    const group = node("div", "row-actions");
    const edit = node("button", "row-action", "تعديل");
    edit.type = "button";
    edit.disabled = state.employees === null;
    edit.setAttribute("aria-label", `تعديل سجل ${employeeLabel(record.employee_id)}`);
    edit.addEventListener("click", () => openRecord(module, record));
    const remove = node("button", "row-action delete", "حذف");
    remove.type = "button";
    remove.setAttribute("aria-label", `حذف سجل ${employeeLabel(record.employee_id)}`);
    remove.addEventListener("click", () => deleteModuleRecord(module, record, remove));
    group.append(edit, remove);
    actions.append(group);
    row.append(actions);
    rows.append(row);
  }
  const empty = moduleElement(module, "empty");
  empty.hidden = filtered.length > 0;
  empty.textContent = search ? "لا توجد نتائج مطابقة للبحث." : "لا توجد سجلات بعد. أضف سجلاً للبدء.";
  moduleElement(module, "count").textContent =
    `عرض ${numberFormat.format(filtered.length)} من ${numberFormat.format(module.records.length)} سجل`;
}

function setupRecordModule(module) {
  module.records = null;
  module.section = $(`#${module.key}`);
  module.section.append($("#record-section-template").content.cloneNode(true));
  moduleElement(module, "heading").textContent = module.label;
  moduleElement(module, "description").textContent = module.description;
  moduleElement(module, "table-title").textContent = `سجلات ${module.label}`;
  moduleElement(module, "search-label").textContent = `البحث في ${module.label}`;
  const headers = moduleElement(module, "headers");
  for (const field of module.fields) headers.append(node("th", "", field.label));
  headers.append(node("th", "", "تاريخ الإضافة"), node("th", "", "الإجراءات"));
  moduleElement(module, "search").addEventListener("input", () => renderRecordModule(module));
  moduleElement(module, "add").addEventListener("click", () => openRecord(module));
}

function makeRecordField(field, record) {
  const wrapper = node("div");
  const id = `record-field-${field.key}`;
  const label = node("label", "", `${field.label}${field.optional ? " (اختياري)" : ""}`);
  label.htmlFor = id;
  let input;
  if (field.options || field.type === "employee") {
    input = document.createElement("select");
    input.add(new Option(field.type === "employee" ? "اختر الموظف" : "اختر من القائمة", ""));
    if (field.type === "employee") {
      for (const employee of state.employees || []) {
        input.add(new Option(employeeLabel(employee.id), String(employee.id)));
      }
    } else {
      for (const option of field.options) input.add(new Option(option, option));
    }
  } else {
    input = document.createElement(field.type === "textarea" ? "textarea" : "input");
    if (input.tagName === "INPUT") input.type = field.type || "text";
    if (field.min) input.min = field.min;
    if (field.max) input.max = field.max;
    if (field.step) input.step = field.step;
    if (!field.type || field.type === "textarea") input.maxLength = field.maxLength || 255;
  }
  input.id = id;
  input.name = field.key;
  input.required = !field.optional;
  if (record && record[field.key] !== null && record[field.key] !== undefined) {
    input.value = String(record[field.key]);
  }
  wrapper.append(label, input);
  return wrapper;
}

function openRecord(module, record = null) {
  activeModule = module;
  editingRecordId = record ? record.id : null;
  $("#record-dialog-title").textContent = `${record ? "تعديل سجل" : "إضافة سجل"} - ${module.label}`;
  $("#record-form-error").hidden = true;
  recordFields.replaceChildren(...module.fields.map((field) => makeRecordField(field, record)));
  recordDialog.showModal();
}

function closeRecordDialog() {
  if (!recordForm.querySelector('button[type="submit"]').disabled) recordDialog.close();
}

$("#record-close").addEventListener("click", closeRecordDialog);
$("#record-cancel").addEventListener("click", closeRecordDialog);
recordDialog.addEventListener("cancel", (event) => {
  if (recordForm.querySelector('button[type="submit"]').disabled) event.preventDefault();
});

recordForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const module = activeModule;
  const button = recordForm.querySelector('button[type="submit"]');
  const errorBox = $("#record-form-error");
  const data = Object.fromEntries(new FormData(recordForm));
  for (const field of module.fields) {
    const value = data[field.key].trim();
    if (!value && !field.optional) {
      errorBox.textContent = "يرجى تعبئة جميع الحقول المطلوبة.";
      errorBox.hidden = false;
      return;
    }
    data[field.key] = value || null;
  }
  if (data.end_date && data.start_date && data.end_date < data.start_date) {
    errorBox.textContent = "يجب ألا يسبق تاريخ النهاية تاريخ البداية.";
    errorBox.hidden = false;
    return;
  }
  data.employee_id = Number(data.employee_id);
  if (data.graduation_year !== undefined) data.graduation_year = Number(data.graduation_year);
  const recordId = editingRecordId;
  button.disabled = true;
  errorBox.hidden = true;
  try {
    const url = recordId === null ? `/${module.key}/` : `/${module.key}/${recordId}`;
    const saved = await request(url, jsonOptions(recordId === null ? "POST" : "PUT", data));
    if (recordId === null) module.records.push(saved);
    else module.records = module.records.map((item) => item.id === recordId ? saved : item);
    recordDialog.close();
    renderRecordModule(module);
    message(recordId === null ? "تمت إضافة السجل بنجاح." : "تم تحديث السجل بنجاح.");
  } catch (error) {
    errorBox.textContent = errorText(error);
    errorBox.hidden = false;
  } finally {
    button.disabled = false;
  }
});

async function deleteModuleRecord(module, record, button) {
  if (!window.confirm(`هل تريد حذف سجل ${employeeLabel(record.employee_id)}؟`)) return;
  button.disabled = true;
  try {
    await request(`/${module.key}/${record.id}`, { method: "DELETE" });
    module.records = module.records.filter((item) => item.id !== record.id);
    renderRecordModule(module);
    message("تم حذف السجل بنجاح.");
  } catch (error) {
    message(errorText(error), true);
    button.disabled = false;
  }
}

async function loadRecordModule(module) {
  try {
    module.records = await request(`/${module.key}/`);
    renderRecordModule(module);
  } catch (error) {
    moduleElement(module, "empty").textContent = "تعذر تحميل السجلات. يرجى تحديث الصفحة.";
    message(`تعذر تحميل سجلات ${module.label}. يرجى تحديث الصفحة.`, true);
  }
}

for (const module of recordModules) {
  setupRecordModule(module);
  loadRecordModule(module);
}
window.addEventListener("employees-updated", () => {
  for (const module of recordModules) renderRecordModule(module);
});
