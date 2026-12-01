
// API GATEWAY URL
const API_URL = "https://5m1oax0lx2.execute-api.eu-central-1.amazonaws.com";


// DISPLAY MESSAGE
function showMessage(message) {
    document.getElementById("message").textContent = message;
}


// LOAD ALL TASKS
async function loadTasks() {

    const taskList = document.getElementById("taskList");

    taskList.textContent = "Loading tasks...";

    try {

        const response = await fetch(`${API_URL}/tasks`);

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to load tasks");
        }

        taskList.innerHTML = "";

        if (data.tasks.length === 0) {

            taskList.textContent = "No tasks available.";

            return;
        }

        data.tasks.forEach(task => {

            const div = document.createElement("div");
            div.className = "task";

            const span = document.createElement("span");
            span.className = "task-title";
            span.textContent = task.title;

            if (task.completed) {
                span.classList.add("completed");
            }

            // COMPLETE / UNDO BUTTON
            const completeButton = document.createElement("button");

            completeButton.textContent =
                task.completed ? "Undo" : "Complete";

            completeButton.onclick = () => updateTask(task);

            // DELETE BUTTON
            const deleteButton = document.createElement("button");

            deleteButton.textContent = "Delete";
            deleteButton.className = "delete";

            deleteButton.onclick = () => deleteTask(task.taskId);

            const actions = document.createElement("div");
            actions.className = "task-actions";

            actions.appendChild(completeButton);
            actions.appendChild(deleteButton);

            div.appendChild(span);
            div.appendChild(actions);

            taskList.appendChild(div);

        });

    } catch (error) {

        taskList.textContent = "Unable to load tasks.";

        console.error(error);

        showMessage(error.message);
    }
}


// ADD NEW TASK
async function addTask() {

    const input = document.getElementById("taskInput");

    const title = input.value.trim();

    if (!title) {
        alert("Please enter a task");
        return;
    }

    try {

        const response = await fetch(`${API_URL}/tasks`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                title: title
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to add task");
        }

        input.value = "";

        showMessage("Task added successfully!");

        await loadTasks();

    } catch (error) {

        alert(error.message);

    }
}


// UPDATE TASK
async function updateTask(task) {

    try {

        const response = await fetch(
            `${API_URL}/tasks/${task.taskId}`,
            {
                method: "PUT",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    completed: !task.completed
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to update task");
        }

        showMessage("Task updated successfully!");

        await loadTasks();

    } catch (error) {

        alert(error.message);

    }
}


// DELETE TASK
async function deleteTask(taskId) {

    if (!confirm("Are you sure you want to delete this task?")) {
        return;
    }

    try {

        const response = await fetch(
            `${API_URL}/tasks/${taskId}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to delete task");
        }

        showMessage("Task deleted successfully!");

        await loadTasks();

    } catch (error) {

        alert(error.message);

    }
}


// BUTTON EVENTS
document.getElementById("addButton")
    .addEventListener("click", addTask);

document.getElementById("refreshButton")
    .addEventListener("click", loadTasks);


// LOAD TASKS WHEN WEBSITE OPENS
loadTasks();
