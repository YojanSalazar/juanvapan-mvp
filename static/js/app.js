const API_BASE = '';

function getToken() {
    return localStorage.getItem('juanvapan_token');
}

function getUserInfo() {
    const info = localStorage.getItem('juanvapan_user');
    return info ? JSON.parse(info) : null;
}

function logout() {
    localStorage.removeItem('juanvapan_token');
    localStorage.removeItem('juanvapan_user');
    window.location.href = '/';
}

async function apiFetch(url, options = {}) {
    try {
        const response = await fetch(API_BASE + url, options);
        const data = await response.json();
        return data;
    } catch (error) {
        console.log('Error en API:', error);
        return { success: false, message: 'Error de conexión' };
    }
}

async function validateToken() {
    const token = getToken();
    if (!token) {
        window.location.href = '/';
        return false;
    }
    const result = await apiFetch('/api/validate-token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token: token })
    });
    if (!result.success) {
        localStorage.removeItem('juanvapan_token');
        localStorage.removeItem('juanvapan_user');
        window.location.href = '/';
        return false;
    }
    return true;
}
