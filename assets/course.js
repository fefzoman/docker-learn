'use strict';
const $ = id => document.getElementById(id);
const ids = [...document.querySelectorAll('[data-lesson]')].map(e => e.id);
const key = 'docker-learn.fieldnotes.v1';
const systemTheme = matchMedia('(prefers-color-scheme: dark)');
const blank = () => ({complete: false, lab: '', notes: ''});
const routeIds = {
    full: [...document.querySelectorAll('#course-menu [data-route=full] li a')].map(a => a.hash.slice(1)),
    intensive: [...$('intensive-menu').querySelectorAll('a')].map(a => a.hash.slice(1)),
};
const routeKey = key + '.route';
try {
    if (localStorage.getItem(routeKey) === 'intensive') $('route').value = 'intensive';
} catch { /* Full route remains available without storage. */ }
let state = {version: 1, theme: 'light', lessons: {}};
function validate(value) {
    if (!value || value.version !== 1 || !['', 'light', 'dark'].includes(value.theme) ||
        !value.lessons || Object.getPrototypeOf(value.lessons) !== Object.prototype) throw Error();
    for (const [id, entry] of Object.entries(value.lessons)) {
        if (!ids.includes(id) || !entry || typeof entry.complete !== 'boolean' ||
            !['', 'simulated', 'live', 'blocked'].includes(entry.lab) ||
            typeof entry.notes !== 'string' || entry.notes.length > 10000) throw Error();
    }
    return value;
}
function save() {
    try { localStorage.setItem(key, JSON.stringify(state)); return true; }
    catch { $('message').textContent = 'Storage unavailable. Export before closing this page.'; return false; }
}
try {
    const raw = localStorage.getItem(key);
    if (raw) state = validate(JSON.parse(raw));
} catch { $('message').textContent = 'Stored progress could not be read. Import a backup or export this session.'; }
function render() {
    const entry = state.lessons[$('record').value] || blank();
    $('complete').checked = entry.complete;
    $('lab-status').value = entry.lab;
    $('notes').value = entry.notes;
    const next = routeIds[$('route').value].find(id => !state.lessons[id]?.complete);
    $('resume').href = next ? '#' + next + '-lab' : '#tracker';
    $('resume').textContent = next ? 'Resume: run or review ' + next + ' experiment →' : 'Review saved evidence →';
    renderTheme();
}
function renderTheme() {
    const theme = state.theme || (systemTheme.matches ? 'dark' : 'light');
    document.documentElement.dataset.theme = theme;
    $('theme').value = state.theme;
    const toggle = $('theme-toggle');
    toggle.title = theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode';
    toggle.setAttribute('aria-label', toggle.title);
    toggle.setAttribute('aria-pressed', String(theme === 'dark'));
    document.querySelector('meta[name="theme-color"]').content = theme === 'dark' ? '#151c20' : '#f7f5ef';
}
function setTheme(theme) {
    state.theme = theme;
    save(); renderTheme();
}
$('theme').onchange = () => setTheme($('theme').value);
$('theme-toggle').onclick = () => setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
systemTheme.addEventListener('change', renderTheme);
$('record').onchange = render;
for (const id of ['complete', 'lab-status', 'notes']) $(id).oninput = () => {
    state.lessons[$('record').value] = {complete: $('complete').checked, lab: $('lab-status').value, notes: $('notes').value};
    save(); render();
};
document.querySelectorAll('[data-track]').forEach(a => a.onclick = () => {
    $('record').value = a.dataset.track; render();
});
function renderRoute() {
    const route = $('route').value;
    document.querySelectorAll('[data-route]').forEach(section => {
        section.hidden = section.dataset.route !== route;
    });
    $('week').querySelector('option[value="+"]').disabled = route === 'intensive';
    $('week').onchange();
    render();
}
$('week').onchange = () => {
    document.querySelectorAll('#course-menu li[data-week]').forEach(row => {
        row.hidden = !!$('week').value && row.dataset.week !== $('week').value;
    });
};
$('route').onchange = () => {
    if ($('route').value === 'intensive' && $('week').value === '+') $('week').value = '';
    try { localStorage.setItem(routeKey, $('route').value); }
    catch { $('message').textContent = 'Route preference could not be saved for reload.'; }
    renderRoute();
};
$('export').onclick = () => {
    $('backup').value = JSON.stringify(state, null, 2);
    $('backup').select();
    $('message').textContent = 'Backup JSON is ready to copy.';
};
$('import').onclick = () => {
    try {
        const backup = $('backup').value;
        if (backup.length > 1500000) throw Error();
        state = validate(JSON.parse(backup));
        if (save()) $('message').textContent = 'Progress imported.';
        render();
    } catch { $('message').textContent = 'Invalid progress JSON. Existing progress was not replaced.'; }
};
function highlightLocation() {
    const target = $(location.hash.slice(1) || 'home');
    const active = (target?.closest('[data-lesson]') || target)?.id;
    document.querySelectorAll('#course-menu a').forEach(link => {
        if (link.hash === '#' + active) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
    });
}
addEventListener('hashchange', highlightLocation);
if (matchMedia('(max-width: 760px)').matches) $('contents').open = false;
for (const id of ['theme-toggle', 'notebook', 'filter-label', 'route-label']) $(id).hidden = false;
highlightLocation();
renderRoute();
