const API_BASE = 'http://localhost:5000/api';

function getToken() {
    return localStorage.getItem('token');
}

function setToken(token) {
    localStorage.setItem('token', token);
}

function getUsername() {
    return localStorage.getItem('username');
}

function setUsername(username) {
    localStorage.setItem('username', username);
}

function clearAuth() {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
}

async function apiCall(endpoint, method = 'GET', body = null, requiresAuth = true) {
    const headers = {
        'Content-Type': 'application/json'
    };
    
    if (requiresAuth) {
        const token = getToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
    }
    
    const options = {
        method,
        headers
    };
    
    if (body) {
        options.body = JSON.stringify(body);
    }
    
    const response = await fetch(`${API_BASE}${endpoint}`, options);
    
    if (response.status === 401) {
        clearAuth();
        window.location.href = '/templates/login.html';
        return null;
    }
    
    const data = await response.json();
    
    if (!response.ok) {
        throw new Error(data.error || 'Request failed');
    }
    
    return data;
}

async function register(username, password) {
    return apiCall('/auth/register', 'POST', { username, password }, false);
}

async function login(username, password) {
    return apiCall('/auth/login', 'POST', { username, password }, false);
}

async function getProjects() {
    return apiCall('/projects');
}

async function createProject(title, doc_type, topic, structure) {
    return apiCall('/projects', 'POST', { title, doc_type, topic, structure });
}

async function getProject(projectId) {
    return apiCall(`/projects/${projectId}`);
}

async function deleteProject(projectId) {
    return apiCall(`/projects/${projectId}`, 'DELETE');
}

async function generateOutline(topic, doc_type, num_items) {
    return apiCall('/generate/outline', 'POST', { topic, doc_type, num_items });
}

async function generateContent(sectionId, maxWords = null) {
    const body = { section_id: sectionId };
    if (maxWords) {
        body.max_words = maxWords;
    }
    return apiCall('/generate/content', 'POST', body);
}

async function refineSection(sectionId, prompt) {
    return apiCall(`/sections/${sectionId}/refine`, 'POST', { prompt });
}

async function addFeedback(sectionId, feedback, comment) {
    return apiCall(`/sections/${sectionId}/feedback`, 'POST', { feedback, comment });
}

async function exportProject(projectId) {
    const token = getToken();
    const response = await fetch(`${API_BASE}/projects/${projectId}/export`, {
        headers: {
            'Authorization': `Bearer ${token}`
        }
    });
    
    if (!response.ok) {
        throw new Error('Export failed');
    }
    
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    
    const contentDisposition = response.headers.get('content-disposition');
    let filename = `project_${projectId}`;
    if (contentDisposition) {
        const matches = /filename="?([^"]+)"?/.exec(contentDisposition);
        if (matches) filename = matches[1];
    }
    
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}
