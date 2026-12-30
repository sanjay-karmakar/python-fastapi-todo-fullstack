// Add Todo JS
const todoForm = document.getElementById('todoForm');
if (todoForm) {
    todoForm.addEventListener('submit', async function (event) {
        event.preventDefault();

        const form = event.target;
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;

        const payload = {
            title: data.title,
            description: data.description,
            priority: parseInt(data.priority),
            complete: false
        };

        try {
            // Set loading state
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span>\n' +
                '  <span>Submitting...</span>';

            const response = await fetch('/todos/create-todo', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${getCookie('access_token')}`
                },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                form.reset(); // Clear the form
            } else {
                // Handle error
                let errorMessage = 'Add new todo failed.';
                try {
                    const errorData = await response.json();
                    errorMessage = Array.isArray(errorData.detail)
                        ? errorData.detail.map(e => `${e.loc[1]}: ${e.msg}`).join('\n')
                        : errorData.detail || errorMessage;
                } catch {
                    errorMessage = `Server error (${response.status}). Please try again.`;
                }
                alert(`Error: ${errorMessage}`);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        } finally {
            // Always reset the button after 1.5s, whether it succeeded or failed
            setTimeout(() => {
                submitBtn.innerHTML = originalText; // Keep innerHTML here in case originalText has an icon
                submitBtn.disabled = false;
            }, 1500);
        }
    });
}

// Edit Todo JS
const editTodoForm = document.getElementById('editTodoForm');
if (editTodoForm) {
    editTodoForm.addEventListener('submit', async function (event) {
        event.preventDefault();
        const form = event.target;
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());
        var url = window.location.pathname;
        const todoId = url.substring(url.lastIndexOf('/') + 1);
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;

        const payload = {
            title: data.title,
            description: data.description,
            priority: parseInt(data.priority),
            complete: data.complete === "on"
        };

        try {
            // Set loading state
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span>\n' +
                '  <span>Updating...</span>';

            const token = getCookie('access_token');
            console.log(token)
            if (!token) {
                throw new Error('Authentication token not found');
            }

            console.log(`${todoId}`)

            const response = await fetch(`/todos/update-todo/${todoId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                window.location.href = '/todos/all-todos'; // Redirect to the todo page
            } else {
                // Handle error
                let errorMessage = 'Edit todo failed.';
                try {
                    const errorData = await response.json();
                    errorMessage = Array.isArray(errorData.detail)
                        ? errorData.detail.map(e => `${e.loc[1]}: ${e.msg}`).join('\n')
                        : errorData.detail || errorMessage;
                } catch {
                    errorMessage = `Server error (${response.status}). Please try again.`;
                }
                alert(`Error: ${errorMessage}`);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        } finally {
            // Always reset the button after 1.5s, whether it succeeded or failed
            setTimeout(() => {
                submitBtn.innerHTML = originalText; // Keep innerHTML here in case originalText has an icon
                submitBtn.disabled = false;
            }, 1500);
        }
    });
}

// Delete Todo from Table List
document.querySelectorAll('.delete-todo-btn').forEach(button => {
    button.addEventListener('click', async function () {
        const todoId = this.dataset.id;

        if (!confirm('Are you sure you want to delete this todo?')) {
            return;
        }

        try {
            const token = getCookie('access_token');
            if (!token) {
                window.location.href = '/auth/login';
                return;
            }

            const response = await fetch(`/todos/delete-todo/${todoId}`, {
                method: 'DELETE',
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            if (response.ok) {
                window.location.href = '/todos/all-todos';
            } else {
                let errorMessage = 'Delete todo failed.';
                try {
                    const errorData = await response.json();
                    errorMessage = Array.isArray(errorData.detail)
                        ? errorData.detail.map(e => `${e.loc[1]}: ${e.msg}`).join('\n')
                        : errorData.detail || errorMessage;
                } catch {
                    errorMessage = `Server error (${response.status}). Please try again.`;
                }
                alert(`Error: ${errorMessage}`);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        }
    });
});


// Login JS
const loginForm = document.getElementById('loginForm');
if (loginForm) {
    loginForm.addEventListener('submit', async function (event) {
        event.preventDefault();

        const form = event.target;
        const formData = new FormData(form);
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;

        const payload = new URLSearchParams();
        for (const [key, value] of formData.entries()) {
            payload.append(key, value);
        }

        try {
            // Set loading state
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span>\n' +
                '  <span>Sign in...</span>';

            const response = await fetch('/auth/token', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded'
                },
                body: payload.toString()
            });

            if (response.ok) {
                // Handle success (e.g., redirect to dashboard)
                const data = await response.json();
                // Delete any cookies available
                logout();
                // Save token to cookie
                document.cookie = `access_token=${data.access_token}; path=/`;
                window.location.href = '/todos/all-todos';
            } else {
                // Handle error
                let errorMessage = 'Sign in failed.';
                try {
                    const errorData = await response.json();
                    errorMessage = Array.isArray(errorData.detail)
                        ? errorData.detail.map(e => `${e.loc[1]}: ${e.msg}`).join('\n')
                        : errorData.detail || errorMessage;
                } catch {
                    errorMessage = `Server error (${response.status}). Please try again.`;
                }
                alert(`Error: ${errorMessage}`);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        } finally {
            // Always reset the button after 1.5s, whether it succeeded or failed
            setTimeout(() => {
                submitBtn.innerHTML = originalText; // Keep innerHTML here in case originalText has an icon
                submitBtn.disabled = false;
            }, 1500);
        }
    });
}

// Register JS
const registrationForm = document.getElementById('registrationForm');
if (registrationForm) {
    registrationForm.addEventListener('submit', async function (event) {
        event.preventDefault();

        const form = event.target;
        const formData = new FormData(form);
        const data = Object.fromEntries(formData.entries());
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;

        if (data.password !== data.confirm_password) {
            alert("Passwords do not match");
            return;
        }

        const payload = {
            email: data.email,
            username: data.username,
            first_name: data.first_name,
            last_name: data.last_name,
            role: 'user',
            phone_number: data.phone_number,
            password: data.password
        };
        // console.log(payload)

        try {
            // Set loading state
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span>\n' +
                '  <span>Creating...</span>';

            const response = await fetch('/auth/create-user', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                // 2. Give visual confirmation on the button
                submitBtn.innerHTML = 'Registration successful!';

                window.location.href = '/auth/login';
            } else {
                // Handle error
                let errorMessage = 'Registration failed.';
                try {
                    const errorData = await response.json();
                    errorMessage = Array.isArray(errorData.detail)
                        ? errorData.detail.map(e => `${e.loc[1]}: ${e.msg}`).join('\n')
                        : errorData.detail || errorMessage;
                } catch {
                    errorMessage = `Server error (${response.status}). Please try again.`;
                }
                alert(`Error: ${errorMessage}`);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        } finally {
            // Always reset the button after 1.5s, whether it succeeded or failed
            setTimeout(() => {
                submitBtn.innerHTML = originalText; // Keep innerHTML here in case originalText has an icon
                submitBtn.disabled = false;
            }, 1500);
        }
    });
}


// Helper function to get a cookie by name
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
};

function logout() {
    // Get all cookies
    const cookies = document.cookie.split(";");

    // Iterate through all cookies and delete each one
    for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i];
        const eqPos = cookie.indexOf("=");
        const name = eqPos > -1 ? cookie.substr(0, eqPos) : cookie;
        // Set the cookie's expiry date to a past date to delete it
        document.cookie = name + "=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/";
    }

    // Redirect to the login page
    window.location.href = '/auth/login';
};