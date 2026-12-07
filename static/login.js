const form = document.getElementById("login-form");
const message = document.getElementById("message");

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    message.textContent = "";

    if (!email) {
        message.textContent = "Please enter your email.";
        return;
    }

    if (password.length < 8) {
        message.textContent =
            "Password must be at least 8 characters.";
        return;
    }

    try {
        const response = await fetch("/users/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                email: email,
                password: password,
            }),
        });

        const data = await response.json();

        if (response.ok) {
            localStorage.setItem(
                "access_token",
                data.access_token
            );

            message.textContent = "Login successful!";
            window.location.href = "/calculations-page";
        } else {
            message.textContent =
                data.error || data.detail || "Invalid credentials.";
        }
    } catch (error) {
        message.textContent = "Unable to connect to the server.";
    }
});
