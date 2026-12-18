const loginTranslations = {
  language: ['Sprache', 'Language'],
  title: ['Anmelden', 'Sign in'],
  intro: ['Melde dich bei TROVIS MANAGER an.', 'Sign in to TROVIS MANAGER.'],
  username: ['Benutzername', 'Username'],
  password: ['Passwort', 'Password'],
  submit: ['Anmelden', 'Sign in'],
  invalid: ['Benutzername oder Passwort ist falsch.', 'Incorrect username or password.'],
  failed: ['Anmeldung nicht möglich. Bitte erneut versuchen.', 'Sign-in failed. Please try again.']
};
const language = document.getElementById('loginLanguage');
const form = document.getElementById('loginForm');
const error = document.getElementById('loginError');
const submit = document.getElementById('loginSubmit');
let errorKey = null;

function translateLogin() {
  const index = language.value === 'en' ? 1 : 0;
  document.documentElement.lang = language.value;
  for (const element of document.querySelectorAll('[data-login]')) {
    element.textContent = loginTranslations[element.dataset.login][index];
  }
  document.title = `TROVIS MANAGER · ${loginTranslations.title[index]}`;
  error.textContent = errorKey ? loginTranslations[errorKey][index] : '';
  error.hidden = !errorKey;
}

try {
  language.value = localStorage.getItem('trovis-language') === 'en' ? 'en' : 'de';
} catch { language.value = 'de'; }
language.onchange = () => {
  try { localStorage.setItem('trovis-language', language.value); } catch {}
  translateLogin();
};
translateLogin();

form.onsubmit = async event => {
  event.preventDefault();
  if (submit.disabled) return;
  errorKey = null;
  translateLogin();
  submit.disabled = true;
  try {
    const response = await fetch('/api/login', {
      method: 'POST', cache: 'no-store', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({username: form.elements.username.value, password: form.elements.password.value})
    });
    if (response.ok) {
      location.replace('/');
      return;
    }
    errorKey = response.status === 401 ? 'invalid' : 'failed';
  } catch { errorKey = 'failed'; }
  form.elements.password.value = '';
  form.elements.password.focus();
  submit.disabled = false;
  translateLogin();
};
