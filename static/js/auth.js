
const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");

async function sendAuthRequest(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.detail || "Something went wrong.");
    }

    return result;
}

if (loginForm) {
    loginForm.addEventListener("submit", async event => {
        event.preventDefault();

        const message = document.getElementById("authMessage");
        message.textContent = "Signing in...";

        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;

        try {
            const result = await sendAuthRequest("/auth/login", {
                email,
                password
            });

            sessionStorage.setItem(
                "cinemaUser",
                result.customer.full_name
            );

            message.textContent = "Login successful!";

            window.location.href = "/";

        } catch (error) {
            message.textContent = error.message;
        }
    });
}

if (registerForm) {
    registerForm.addEventListener("submit", async event => {
        event.preventDefault();

        const message = document.getElementById("authMessage");
        message.textContent = "Creating your account...";

        const full_name =
            document.getElementById("fullName").value;

        const email =
            document.getElementById("email").value;

        const password =
            document.getElementById("password").value;

        try {
            await sendAuthRequest("/auth/register", {
                full_name,
                email,
                password
            });

            message.textContent =
                "Registration successful! Redirecting to sign in...";

            setTimeout(() => {
                window.location.href = "/login.html";
            }, 1200);

        } catch (error) {
            message.textContent = error.message;
        }
    });
}
