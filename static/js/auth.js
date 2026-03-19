document.addEventListener('DOMContentLoaded', function() {
    const registerForm = document.getElementById('registerForm');
    const loginForm = document.getElementById('loginForm');

    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }

    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
});

function calculateBMI(height, weight) {
    const heightInMeters = height / 100;
    return weight / (heightInMeters * heightInMeters);
}

async function handleRegister(e) {
    e.preventDefault();

    const name = document.getElementById('name').value.trim();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirm_password').value;
    const age = parseInt(document.getElementById('age').value, 10);
    const bmiInput = document.getElementById('bmi').value;
    const heightInput = document.getElementById('height').value;
    const weightInput = document.getElementById('weight').value;

    if (!name || name.length < 2) {
        showMessage('Please enter your full name.', 'error');
        return;
    }

    if (!email) {
        showMessage('Please enter your email address.', 'error');
        return;
    }

    if (password !== confirmPassword) {
        showMessage('Passwords do not match.', 'error');
        return;
    }

    if (password.length < 6) {
        showMessage('Password must be at least 6 characters long.', 'error');
        return;
    }

    if (Number.isNaN(age) || age < 13 || age > 60) {
        showMessage('Age must be between 13 and 60.', 'error');
        return;
    }

    let bmi = null;
    let height = null;
    let weight = null;

    if (bmiInput) {
        bmi = parseFloat(bmiInput);
        if (Number.isNaN(bmi) || bmi < 10 || bmi > 50) {
            showMessage('BMI must be between 10 and 50.', 'error');
            return;
        }
    } else if (heightInput && weightInput) {
        height = parseFloat(heightInput);
        weight = parseFloat(weightInput);

        if (Number.isNaN(height) || height < 100 || height > 250) {
            showMessage('Height must be between 100 and 250 cm.', 'error');
            return;
        }

        if (Number.isNaN(weight) || weight < 30 || weight > 200) {
            showMessage('Weight must be between 30 and 200 kg.', 'error');
            return;
        }

        bmi = calculateBMI(height, weight);
    } else {
        showMessage('Please provide either BMI or both height and weight.', 'error');
        return;
    }

    const data = {
        name,
        email,
        password,
        age,
        bmi: parseFloat(bmi.toFixed(1)),
        height,
        weight
    };

    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            showMessage('Registration successful. Redirecting to login...', 'success');
            setTimeout(() => {
                window.location.href = '/login';
            }, 1200);
        } else {
            showMessage(result.error || 'Registration failed.', 'error');
        }
    } catch (error) {
        console.error('Registration error:', error);
        showMessage('Unable to connect right now. Please try again.', 'error');
    }
}

async function handleLogin(e) {
    e.preventDefault();

    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;

    if (!email || !password) {
        showMessage('Please enter both email and password.', 'error');
        return;
    }

    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });

        const result = await response.json();

        if (response.ok) {
            showMessage('Login successful. Redirecting...', 'success');
            setTimeout(() => {
                window.location.href = '/cycle';
            }, 900);
        } else {
            showMessage(result.error || 'Login failed.', 'error');
        }
    } catch (error) {
        console.error('Login error:', error);
        showMessage('Unable to connect right now. Please try again.', 'error');
    }
}

function showMessage(message, type) {
    const messageDiv = document.getElementById('message');
    if (!messageDiv) {
        return;
    }

    messageDiv.textContent = message;
    messageDiv.className = `message ${type}`;
    messageDiv.classList.remove('hidden');

    if (type !== 'success') {
        setTimeout(() => {
            messageDiv.classList.add('hidden');
        }, 5000);
    }
}
