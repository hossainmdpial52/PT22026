// script.js
// Frontend logic for the Task Management System.
// The browser talks only to the Nginx container.
// Nginx forwards every /api/ request to the backend container.

const API_URL = "/api/tasks";
const HEALTH_URL = "/api/health";

const taskForm = document.getElementById("taskForm");
const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const taskList = document.getElementById("taskList");
const summary = document.getElementById("summary");
const message = document.getElementById("message");
const statusBadge = document.getElementById("status");

// Show a short message under the form (green for info, red for errors)
function showMessage(text, isError) {
  message.textContent = text;
  message.className = isError ? "message error" : "message";
}

// Ask the backend if it can reach the database and show the result
async function checkHealth() {
  try {
    const response = await fetch(HEALTH_URL);
    const data = await response.json();
    if (response.ok && data.status === "ok") {
      statusBadge.textContent = "Backend and database connected";
      statusBadge.className = "status ok";
    } else {
      throw new Error("Health check failed");
    }
  } catch (error) {
    statusBadge.textContent = "Backend or database not reachable";
    statusBadge.className = "status error";
  }
}

// Load all tasks from the backend and draw them
async function loadTasks() {
  try {
    const response = await fetch(API_URL);
    if (!response.ok) {
      throw new Error("Request failed");
    }
    const tasks = await response.json();
    renderTasks(tasks);
  } catch (error) {
    showMessage("Could not load tasks. Is the backend running?", true);
  }
}

// Draw the list of tasks on the page
function renderTasks(tasks) {
  taskList.replaceChildren();

  const completedCount = tasks.filter(function (task) {
    return task.completed;
  }).length;
  summary.textContent = tasks.length + " tasks, " + completedCount + " completed";

  if (tasks.length === 0) {
    const empty = document.createElement("li");
    empty.className = "empty";
    empty.textContent = "No tasks yet. Add your first task above.";
    taskList.appendChild(empty);
    return;
  }

  tasks.forEach(function (task) {
    const item = document.createElement("li");
    item.className = task.completed ? "task done" : "task";

    const info = document.createElement("div");
    info.className = "info";

    const title = document.createElement("strong");
    title.textContent = task.title;
    info.appendChild(title);

    if (task.description) {
      const description = document.createElement("p");
      description.textContent = task.description;
      info.appendChild(description);
    }

    const date = document.createElement("small");
    date.textContent = "Created: " + task.created_at;
    info.appendChild(date);

    const actions = document.createElement("div");
    actions.className = "actions";

    const toggleButton = document.createElement("button");
    toggleButton.type = "button";
    toggleButton.className = "btn-toggle";
    toggleButton.textContent = task.completed ? "Undo" : "Complete";
    toggleButton.addEventListener("click", function () {
      toggleTask(task);
    });

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "btn-delete";
    deleteButton.textContent = "Delete";
    deleteButton.addEventListener("click", function () {
      deleteTask(task);
    });

    actions.appendChild(toggleButton);
    actions.appendChild(deleteButton);
    item.appendChild(info);
    item.appendChild(actions);
    taskList.appendChild(item);
  });
}

// Add a new task
taskForm.addEventListener("submit", async function (event) {
  event.preventDefault();
  showMessage("", false);

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: titleInput.value,
        description: descriptionInput.value,
      }),
    });
    const data = await response.json();
    if (!response.ok) {
      showMessage(data.error || "Could not add the task.", true);
      return;
    }
    taskForm.reset();
    showMessage("Task added.", false);
    loadTasks();
  } catch (error) {
    showMessage("Could not reach the backend.", true);
  }
});

// Mark a task as completed or not completed
async function toggleTask(task) {
  try {
    const response = await fetch(API_URL + "/" + task.id, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ completed: !task.completed }),
    });
    if (!response.ok) {
      throw new Error("Update failed");
    }
    showMessage("", false);
    loadTasks();
  } catch (error) {
    showMessage("Could not update the task.", true);
  }
}

// Delete a task after the user confirms
async function deleteTask(task) {
  if (!window.confirm('Delete the task "' + task.title + '"?')) {
    return;
  }
  try {
    const response = await fetch(API_URL + "/" + task.id, { method: "DELETE" });
    if (!response.ok) {
      throw new Error("Delete failed");
    }
    showMessage("Task deleted.", false);
    loadTasks();
  } catch (error) {
    showMessage("Could not delete the task.", true);
  }
}

// Run when the page opens
checkHealth();
loadTasks();