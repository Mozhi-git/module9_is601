const token = localStorage.getItem("access_token");

if (!token) {
    window.location.href = "/login";
}

const form = document.getElementById("calculation-form");
const message = document.getElementById("message");
const tableBody = document.getElementById("calculations-body");

const formTitle = document.getElementById("form-title");
const submitButton = document.getElementById("submit-button");
const cancelEditButton = document.getElementById("cancel-edit");

let editingId = null;


function showMessage(text) {
    message.textContent = text;
}


async function apiRequest(url, options = {}) {
    const headers = {
        Authorization: `Bearer ${token}`,
        ...(options.headers || {}),
    };

    if (options.body) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(url, {
        ...options,
        headers,
    });

    if (response.status === 401) {
        localStorage.removeItem("access_token");
        window.location.href = "/login";
        return null;
    }

    if (response.status === 204) {
        return {
            response,
            data: null,
        };
    }

    let data = {};

    try {
        data = await response.json();
    } catch (error) {
        data = {};
    }

    return {
        response,
        data,
    };
}


function validateCalculation(a, b, type) {
    if (!Number.isFinite(a) || !Number.isFinite(b)) {
        return "Both operands must be valid numbers.";
    }

    const validTypes = [
        "Add",
        "Sub",
        "Multiply",
        "Divide",
    ];

    if (!validTypes.includes(type)) {
        return "Please select a valid operation.";
    }

    if (type === "Divide" && b === 0) {
        return "Cannot divide by zero.";
    }

    return null;
}


function resetForm() {
    editingId = null;

    form.reset();

    formTitle.textContent = "Add Calculation";
    submitButton.textContent = "Add Calculation";
    cancelEditButton.hidden = true;
}


async function loadCalculations() {
    const result = await apiRequest("/calculations");

    if (!result) {
        return;
    }

    if (!result.response.ok) {
        showMessage(
            result.data.error ||
            result.data.detail ||
            "Unable to load calculations."
        );
        return;
    }

    tableBody.innerHTML = "";

    result.data.forEach((calculation) => {
        const row = document.createElement("tr");

        row.innerHTML = `
            <td>${calculation.id}</td>
            <td>${calculation.a}</td>
            <td>${calculation.b}</td>
            <td>${calculation.type}</td>
            <td>${calculation.result}</td>
            <td>
                <button
                    type="button"
                    data-action="read"
                    data-id="${calculation.id}"
                >
                    View
                </button>

                <button
                    type="button"
                    data-action="edit"
                    data-id="${calculation.id}"
                >
                    Edit
                </button>

                <button
                    type="button"
                    data-action="delete"
                    data-id="${calculation.id}"
                >
                    Delete
                </button>
            </td>
        `;

        tableBody.appendChild(row);
    });
}


async function readCalculation(id) {
    const result = await apiRequest(`/calculations/${id}`);

    if (!result) {
        return;
    }

    if (!result.response.ok) {
        showMessage(
            result.data.error ||
            result.data.detail ||
            "Unable to read calculation."
        );
        return;
    }

    const calculation = result.data;

    document.getElementById("detail-id").textContent =
        calculation.id;

    document.getElementById("detail-a").textContent =
        calculation.a;

    document.getElementById("detail-b").textContent =
        calculation.b;

    document.getElementById("detail-type").textContent =
        calculation.type;

    document.getElementById("detail-result").textContent =
        calculation.result;

    document.getElementById("detail-card").style.display =
        "block";

    showMessage("Calculation loaded.");
}


async function beginEdit(id) {
    const result = await apiRequest(`/calculations/${id}`);

    if (!result) {
        return;
    }

    if (!result.response.ok) {
        showMessage(
            result.data.error ||
            result.data.detail ||
            "Unable to load calculation."
        );
        return;
    }

    const calculation = result.data;

    editingId = calculation.id;

    document.getElementById("a").value = calculation.a;
    document.getElementById("b").value = calculation.b;
    document.getElementById("type").value = calculation.type;

    formTitle.textContent = "Edit Calculation";
    submitButton.textContent = "Save Changes";
    cancelEditButton.hidden = false;

    showMessage(`Editing calculation ${calculation.id}.`);
}


async function deleteCalculation(id) {
    const result = await apiRequest(
        `/calculations/${id}`,
        {
            method: "DELETE",
        }
    );

    if (!result) {
        return;
    }

    if (!result.response.ok) {
        showMessage(
            result.data?.error ||
            result.data?.detail ||
            "Unable to delete calculation."
        );
        return;
    }

    showMessage("Calculation deleted.");

    resetForm();
    await loadCalculations();
}


form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const a = Number(document.getElementById("a").value);
    const b = Number(document.getElementById("b").value);
    const type = document.getElementById("type").value;

    const validationError =
        validateCalculation(a, b, type);

    if (validationError) {
        showMessage(validationError);
        return;
    }

    const payload = {
        a,
        b,
        type,
    };

    let result;

    if (editingId === null) {
        result = await apiRequest(
            "/calculations",
            {
                method: "POST",
                body: JSON.stringify(payload),
            }
        );
    } else {
        result = await apiRequest(
            `/calculations/${editingId}`,
            {
                method: "PUT",
                body: JSON.stringify(payload),
            }
        );
    }

    if (!result) {
        return;
    }

    if (!result.response.ok) {
        showMessage(
            result.data.error ||
            result.data.detail ||
            "Unable to save calculation."
        );
        return;
    }

    if (editingId === null) {
        showMessage("Calculation created successfully.");
    } else {
        showMessage("Calculation updated successfully.");
    }

    resetForm();
    await loadCalculations();
});


tableBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button");

    if (!button) {
        return;
    }

    const id = button.dataset.id;
    const action = button.dataset.action;

    if (action === "read") {
        await readCalculation(id);
    }

    if (action === "edit") {
        await beginEdit(id);
    }

    if (action === "delete") {
        await deleteCalculation(id);
    }
});


cancelEditButton.addEventListener("click", () => {
    resetForm();
    showMessage("Edit cancelled.");
});


document
    .getElementById("refresh-button")
    .addEventListener("click", loadCalculations);


document
    .getElementById("logout-button")
    .addEventListener("click", () => {
        localStorage.removeItem("access_token");
        window.location.href = "/login";
    });


loadCalculations();
