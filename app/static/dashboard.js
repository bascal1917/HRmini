"use strict";

const state = { departments: null, employees: null, editingId: null };
const $ = (selector) => document.querySelector(selector);
const departmentForm = $("#department-form");
const employeeForm = $("#employee-form");
const employeeDialog = $("#employee-dialog");
const departmentSelect = $("#employee-department");
const statusNames = { active: "على رأس العمل", on_leave: "في إجازة", inactive: "غير نشط" };
const numberFormat = new Intl.NumberFormat("ar");

function updateNavigation() {
  const links = document.querySelectorAll(".navigation a");
  const selected = [...links].find((link) => link.hash === window.location.hash) || links[0];
  for (const link of links) {
    if (link === selected) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
  for (const section of document.querySelectorAll(".content > section")) {
    section.hidden = `#${section.id}` !== selected.hash;
  }
  const title = selected.lastChild.textContent.trim();
  $(".breadcrumb strong").textContent = title;
  document.title = `${title} | HRmini`;
}

window.addEventListener("hashchange", () => {
  updateNavigation();
  window.scrollTo({ top: 0, behavior: "instant" });
});
updateNavigation();

function message(text, isError = false) {
  const notice = $("#notice");
  notice.textContent = text;
  notice.classList.toggle("error", isError);
  notice.hidden = false;
}

function errorText(error) {
  if (error.status === 409) return "الرقم الوظيفي مستخدم بالفعل. يرجى اختيار رقم آخر.";
  if (error.status === 404) return "لم يعد الموظف أو القسم موجوداً. يرجى تحديث الصفحة.";
  if (error.status === 422) return "يرجى التحقق من البيانات المدخلة والمحاولة مجدداً.";
  return "تعذر الاتصال بالخادم أو إتمام الطلب. يرجى المحاولة مجدداً.";
}

async function request(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = new Error(`HTTP ${response.status}`);
    error.status = response.status;
    throw error;
  }
  return response.status === 204 ? null : response.json();
}

function jsonOptions(method, data) {
  return { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) };
}

function node(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function updateControls() {
  const departmentsReady = state.departments !== null;
  departmentForm.querySelector('button[type="submit"]').disabled = !departmentsReady;
  $("#add-employee").disabled = !departmentsReady || state.employees === null || state.departments.length === 0;
  $("#add-employee").title = departmentsReady && state.departments.length === 0 ? "أضف قسماً أولاً" : "";
}

function renderDepartments() {
  const list = $("#department-list");
  list.replaceChildren();
  $("#department-count").textContent = numberFormat.format(state.departments.length);
  if (!state.departments.length) {
    list.append(node("p", "empty-state", "لا توجد أقسام بعد. أضف أول قسم للبدء."));
  }
  for (const department of state.departments) {
    const item = node("div", "department-item");
    const avatar = node("span", "department-avatar", "▦");
    avatar.setAttribute("aria-hidden", "true");
    const name = node("div", "department-name");
    name.append(node("strong", "", department.name_ar), node("span", "", department.name_en));
    item.append(avatar, name, node("span", "department-code", department.code));
    list.append(item);
  }
  const selected = departmentSelect.value;
  departmentSelect.replaceChildren(new Option("اختر القسم", ""));
  for (const department of state.departments) {
    departmentSelect.add(new Option(department.name_ar, String(department.id)));
  }
  departmentSelect.value = selected;
  updateControls();
  if (state.employees !== null) renderEmployees();
}

function renderEmployees() {
  const rows = $("#employee-rows");
  rows.replaceChildren();
  $("#employee-count").textContent = numberFormat.format(state.employees.length);
  const search = $("#employee-search").value.trim().toLocaleLowerCase("ar");
  const departments = new Map((state.departments || []).map((department) => [department.id, department.name_ar]));
  const filtered = state.employees.filter((employee) => {
    const terms = [employee.full_name_ar, employee.employee_code, employee.email, employee.phone,
      employee.job_title, departments.get(employee.department_id) || "", statusNames[employee.status] || ""];
    return terms.some((term) => term.toLocaleLowerCase("ar").includes(search));
  });
  for (const employee of filtered) {
    const row = node("tr");
    const name = node("td");
    name.append(node("strong", "", employee.full_name_ar));
    const contact = node("td", "employee-contact");
    contact.append(node("span", "", employee.email), node("span", "", employee.phone));
    const status = node("td");
    status.append(node("span", `status-pill ${employee.status}`, statusNames[employee.status] || employee.status));
    const actions = node("td");
    const actionGroup = node("div", "row-actions");
    const edit = node("button", "row-action", "تعديل");
    edit.type = "button";
    edit.disabled = state.departments === null;
    edit.setAttribute("aria-label", `تعديل ${employee.full_name_ar}`);
    edit.addEventListener("click", () => openEmployee(employee));
    const remove = node("button", "row-action delete", "حذف");
    remove.type = "button";
    remove.setAttribute("aria-label", `حذف ${employee.full_name_ar}`);
    remove.addEventListener("click", () => deleteEmployee(employee, remove));
    actionGroup.append(edit, remove);
    actions.append(actionGroup);
    row.append(name, node("td", "", employee.employee_code),
      node("td", "", departments.get(employee.department_id) || "—"),
      node("td", "", employee.job_title), contact, status, actions);
    rows.append(row);
  }
  const empty = $("#employee-empty");
  empty.hidden = filtered.length > 0;
  empty.textContent = search ? "لا توجد نتائج مطابقة للبحث." : "لا يوجد موظفون بعد. أضف أول موظف للبدء.";
  $("#employee-result-count").textContent = `عرض ${numberFormat.format(filtered.length)} من ${numberFormat.format(state.employees.length)} موظف`;
  updateControls();
  window.dispatchEvent(new Event("employees-updated"));
}

async function loadData() {
  const [departments, employees] = await Promise.allSettled([
    request("/departments/"), request("/employees/")
  ]);
  if (departments.status === "fulfilled") {
    state.departments = departments.value;
    renderDepartments();
  } else {
    $("#department-list").replaceChildren(node("p", "empty-state", "تعذر تحميل الأقسام."));
  }
  if (employees.status === "fulfilled") {
    state.employees = employees.value;
    renderEmployees();
  } else {
    $("#employee-empty").textContent = "تعذر تحميل الموظفين.";
  }
  updateControls();
  if (departments.status === "rejected" || employees.status === "rejected") {
    message("تعذر تحميل بعض البيانات. يرجى تحديث الصفحة للمحاولة مجدداً.", true);
  }
}

departmentForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = departmentForm.querySelector('button[type="submit"]');
  const data = Object.fromEntries(new FormData(departmentForm));
  for (const key of Object.keys(data)) data[key] = data[key].trim();
  if (Object.values(data).some((value) => !value)) {
    message("يرجى إدخال بيانات القسم كاملة.", true);
    return;
  }
  button.disabled = true;
  try {
    const department = await request("/departments/", jsonOptions("POST", data));
    state.departments.push(department);
    departmentForm.reset();
    renderDepartments();
    message("تمت إضافة القسم بنجاح.");
  } catch (error) {
    message(errorText(error), true);
  } finally {
    updateControls();
  }
});

function openEmployee(employee = null) {
  state.editingId = employee ? employee.id : null;
  employeeForm.reset();
  $("#employee-form-error").hidden = true;
  $("#employee-dialog-title").textContent = employee ? "تعديل بيانات الموظف" : "إضافة موظف";
  if (employee) {
    for (const [key, value] of Object.entries(employee)) {
      const field = employeeForm.elements.namedItem(key);
      if (field) field.value = String(value);
    }
  } else {
    departmentSelect.value = "";
  }
  employeeDialog.showModal();
}

$("#add-employee").addEventListener("click", () => openEmployee());
function closeEmployeeDialog() {
  if (!employeeForm.querySelector('button[type="submit"]').disabled) employeeDialog.close();
}
$("#close-dialog").addEventListener("click", closeEmployeeDialog);
$("#cancel-dialog").addEventListener("click", closeEmployeeDialog);
employeeDialog.addEventListener("cancel", (event) => {
  if (employeeForm.querySelector('button[type="submit"]').disabled) event.preventDefault();
});
$("#employee-search").addEventListener("input", () => {
  if (state.employees !== null) renderEmployees();
});

employeeForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = employeeForm.querySelector('button[type="submit"]');
  const errorBox = $("#employee-form-error");
  const data = Object.fromEntries(new FormData(employeeForm));
  for (const key of Object.keys(data)) data[key] = data[key].trim();
  if (Object.values(data).some((value) => !value)) {
    errorBox.textContent = "يرجى تعبئة جميع الحقول.";
    errorBox.hidden = false;
    return;
  }
  data.department_id = Number(data.department_id);
  const editingId = state.editingId;
  button.disabled = true;
  errorBox.hidden = true;
  try {
    const employee = await request(editingId === null ? "/employees/" : `/employees/${editingId}`,
      jsonOptions(editingId === null ? "POST" : "PUT", data));
    if (editingId === null) state.employees.push(employee);
    else state.employees = state.employees.map((item) => item.id === editingId ? employee : item);
    employeeDialog.close();
    renderEmployees();
    message(editingId === null ? "تمت إضافة الموظف بنجاح." : "تم تحديث بيانات الموظف بنجاح.");
  } catch (error) {
    errorBox.textContent = errorText(error);
    errorBox.hidden = false;
  } finally {
    button.disabled = false;
  }
});

async function deleteEmployee(employee, button) {
  if (!window.confirm(`هل تريد حذف الموظف «${employee.full_name_ar}»؟`)) return;
  button.disabled = true;
  try {
    await request(`/employees/${employee.id}`, { method: "DELETE" });
    state.employees = state.employees.filter((item) => item.id !== employee.id);
    renderEmployees();
    message("تم حذف الموظف بنجاح.");
  } catch (error) {
    message(error.status === 409 ? "لا يمكن حذف الموظف قبل حذف سجلاته المرتبطة." : errorText(error), true);
    button.disabled = false;
  }
}

loadData();
