// Change this to your backend URL (EC2-2 public IP or domain) when deploying
const API_BASE = "http://localhost:5000";

const taskList = document.getElementById("task-list");
const taskForm = document.getElementById("task-form");
const titleInput = document.getElementById("title");
const descInput = document.getElementById("description");

async function fetchTasks() {
  try {
    const res = await fetch(`${API_BASE}/tasks`);
    const tasks = await res.json();
    renderTasks(tasks);
  } catch (err) {
    taskList.innerHTML = `<li class="empty">Failed to load tasks.</li>`;
    console.error(err);
  }
}

function renderTasks(tasks) {
  taskList.innerHTML = "";
  if (!tasks.length) {
    taskList.innerHTML = `<li class="empty">No tasks yet. Add one above!</li>`;
    return;
  }

  tasks.forEach((task) => {
    const li = document.createElement("li");
    li.className = `task ${task.status === "completed" ? "completed" : ""}`;

    li.innerHTML = `
      <div class="task-body">
        <div class="task-title">${escapeHtml(task.title)}</div>
        ${task.description ? `<div class="task-desc">${escapeHtml(task.description)}</div>` : ""}
      </div>
      <div class="task-actions">
        <button class="btn-toggle">${task.status === "completed" ? "Undo" : "Done"}</button>
        <button class="btn-edit">Edit</button>
        <button class="btn-delete">Delete</button>
      </div>
    `;

    li.querySelector(".btn-toggle").onclick = () => toggleTask(task);
    li.querySelector(".btn-edit").onclick = () => editTask(task);
    li.querySelector(".btn-delete").onclick = () => deleteTask(task.id);

    taskList.appendChild(li);
  });
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

async function addTask(e) {
  e.preventDefault();
  const title = titleInput.value.trim();
  const description = descInput.value.trim();
  if (!title) return;

  await fetch(`${API_BASE}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, description }),
  });

  titleInput.value = "";
  descInput.value = "";
  fetchTasks();
}

async function toggleTask(task) {
  const newStatus = task.status === "completed" ? "pending" : "completed";
  await fetch(`${API_BASE}/tasks/${task.id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: newStatus }),
  });
  fetchTasks();
}

async function editTask(task) {
  const newTitle = prompt("Edit title:", task.title);
  if (newTitle === null) return;
  const newDesc = prompt("Edit description:", task.description || "");
  if (newDesc === null) return;

  await fetch(`${API_BASE}/tasks/${task.id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: newTitle.trim(), description: newDesc.trim() }),
  });
  fetchTasks();
}

async function deleteTask(id) {
  if (!confirm("Delete this task?")) return;
  await fetch(`${API_BASE}/tasks/${id}`, { method: "DELETE" });
  fetchTasks();
}

taskForm.addEventListener("submit", addTask);
fetchTasks();