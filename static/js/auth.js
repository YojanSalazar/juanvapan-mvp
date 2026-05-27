document.addEventListener('DOMContentLoaded', function() {
    // If already logged in, redirect
    const token = localStorage.getItem('juanvapan_token');
    if (token) {
        window.location.href = '/index';
        return;
    }

    const form = document.getElementById('login-form');
    const errorMsg = document.getElementById('error-message');

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        errorMsg.style.display = 'none';

        const username = document.getElementById('username').value.trim();
        const password = document.getElementById('password').value.trim();

        if (!username || !password) {
            errorMsg.textContent = 'Ingrese usuario y contraseña';
            errorMsg.style.display = 'block';
            return;
        }

        const result = await apiFetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });

        if (result.success) {
            localStorage.setItem('juanvapan_token', result.token);
            localStorage.setItem('juanvapan_user', JSON.stringify({
                username: result.username,
                rol: result.rol
            }));
            window.location.href = '/index';
        } else {
            errorMsg.textContent = result.message || 'Credenciales inválidas';
            errorMsg.style.display = 'block';
        }
    });
});
