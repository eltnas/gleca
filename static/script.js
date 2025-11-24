const API_BASE = '/api';

// State
let currentUser = null;
let currentLesson = null;
let quizAnswers = {};

// DOM Elements
const views = {
    login: document.getElementById('login-view'),
    register: document.getElementById('register-view'),
    dashboard: document.getElementById('dashboard-view'),
    lesson: document.getElementById('lesson-view'),
    quiz: document.getElementById('quiz-view'),
    result: document.getElementById('result-view')
};

// Navigation
function showView(viewName) {
    Object.values(views).forEach(el => el.classList.add('hidden'));
    views[viewName].classList.remove('hidden');
}

// Auth
async function login(email, password) {
    try {
        const res = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await res.json();
        
        if (res.ok) {
            currentUser = data.user;
            document.getElementById('user-name').textContent = currentUser.name;
            document.getElementById('auth-buttons').classList.add('hidden');
            document.getElementById('user-info').classList.remove('hidden');
            loadDashboard();
        } else {
            alert(data.error);
        }
    } catch (err) {
        console.error(err);
        alert('Erro ao conectar com o servidor');
    }
}

async function register(name, email, password) {
    try {
        const res = await fetch(`${API_BASE}/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, password })
        });
        const data = await res.json();
        
        if (res.ok) {
            alert('Cadastro realizado com sucesso! Faça login.');
            showView('login');
        } else {
            alert(data.error);
        }
    } catch (err) {
        console.error(err);
        alert('Erro ao conectar com o servidor');
    }
}

function logout() {
    currentUser = null;
    document.getElementById('auth-buttons').classList.remove('hidden');
    document.getElementById('user-info').classList.add('hidden');
    showView('login');
}

// Dashboard
async function loadDashboard() {
    showView('dashboard');
    try {
        const res = await fetch(`${API_BASE}/lessons`);
        const lessons = await res.json();
        
        const grid = document.getElementById('lessons-grid');
        grid.innerHTML = lessons.map(lesson => `
            <div class="lesson-card">
                <div class="lesson-content">
                    <h3 class="lesson-title">${lesson.title}</h3>
                    <p>${lesson.description}</p>
                    <button onclick="startLesson(${lesson.id}, '${lesson.title}', '${lesson.video_url}')" style="margin-top: 1rem;">
                        Iniciar Aula
                    </button>
                </div>
            </div>
        `).join('');
    } catch (err) {
        console.error(err);
    }
}

// Lesson
function startLesson(id, title, videoUrl) {
    currentLesson = { id, title, videoUrl };
    document.getElementById('lesson-title-display').textContent = title;
    document.getElementById('video-frame').src = videoUrl;
    showView('lesson');
}

async function startQuiz() {
    showView('quiz');
    quizAnswers = {};
    try {
        const res = await fetch(`${API_BASE}/lessons/${currentLesson.id}/quiz`);
        const questions = await res.json();
        
        const container = document.getElementById('quiz-questions');
        container.innerHTML = questions.map((q, index) => `
            <div class="question-block">
                <h4>${index + 1}. ${q.question_text}</h4>
                <div class="options-grid">
                    ${['a', 'b', 'c', 'd'].map(opt => `
                        <button class="option-btn" onclick="selectOption(${q.id}, '${opt.toUpperCase()}', this)">
                            ${opt.toUpperCase()}) ${q[`option_${opt}`]}
                        </button>
                    `).join('')}
                </div>
            </div>
        `).join('');
    } catch (err) {
        console.error(err);
    }
}

function selectOption(questionId, option, btnElement) {
    quizAnswers[questionId] = option;
    
    // Visual feedback
    const parent = btnElement.parentElement;
    Array.from(parent.children).forEach(child => child.classList.remove('selected'));
    btnElement.classList.add('selected');
}

async function submitQuiz() {
    if (Object.keys(quizAnswers).length === 0) {
        alert('Responda as perguntas antes de enviar.');
        return;
    }
    
    try {
        const res = await fetch(`${API_BASE}/submit`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: currentUser.id,
                lesson_id: currentLesson.id,
                answers: quizAnswers
            })
        });
        const result = await res.json();
        
        if (res.ok) {
            showResult(result.score, result.total);
        } else {
            alert('Erro ao enviar respostas');
        }
    } catch (err) {
        console.error(err);
    }
}

function showResult(score, total) {
    showView('result');
    document.getElementById('score-value').textContent = `${score} / ${total}`;
    
    const percentage = (score / total) * 100;
    const message = percentage >= 70 ? 'Parabéns! Você foi aprovado.' : 'Tente novamente para melhorar sua nota.';
    document.getElementById('result-message').textContent = message;
}

// Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    // Auth Forms
    document.getElementById('login-form').addEventListener('submit', e => {
        e.preventDefault();
        login(document.getElementById('login-email').value, document.getElementById('login-pass').value);
    });
    
    document.getElementById('register-form').addEventListener('submit', e => {
        e.preventDefault();
        register(
            document.getElementById('reg-name').value,
            document.getElementById('reg-email').value,
            document.getElementById('reg-pass').value
        );
    });
    
    // Navigation Links
    document.getElementById('link-register').addEventListener('click', () => showView('register'));
    document.getElementById('link-login').addEventListener('click', () => showView('login'));
    document.getElementById('btn-logout').addEventListener('click', logout);
    
    // Lesson/Quiz
    document.getElementById('btn-start-quiz').addEventListener('click', startQuiz);
    document.getElementById('btn-submit-quiz').addEventListener('click', submitQuiz);
    document.getElementById('btn-back-dashboard').addEventListener('click', loadDashboard);
});
