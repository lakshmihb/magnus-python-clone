/* ═══════════════════════════════════════════
   Magnus — Global JavaScript Utilities
   ═══════════════════════════════════════════ */

// ─── CSRF Token Helper ───
function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute('content') : '';
}

// ─── Generic API Fetch ───
async function apiFetch(url, method = 'GET', body = null) {
  const opts = {
    method,
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCsrfToken(),
    },
  };
  if (body && method !== 'GET') opts.body = JSON.stringify(body);
  try {
    const res = await fetch(url, opts);
    const json = await res.json();
    if (!res.ok && !json.success) json.success = false;
    return json;
  } catch (err) {
    console.error('API error:', err);
    return { success: false, message: 'Network error. Please try again.' };
  }
}

// ─── Toast Notifications ───
let toastInstance = null;
function showToast(message, type = 'success') {
  const toastEl = document.getElementById('appToast');
  if (!toastEl) return;
  const msgEl = document.getElementById('toastMsg');
  if (msgEl) msgEl.textContent = message;
  toastEl.className = `toast align-items-center border-0 toast-${type}`;
  if (!toastInstance) toastInstance = new bootstrap.Toast(toastEl, { delay: 3500 });
  toastInstance.show();
}

// ─── Sidebar Toggle ───
function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const wrapper = document.getElementById('mainWrapper');
  if (!sidebar) return;
  if (window.innerWidth <= 992) {
    sidebar.classList.toggle('mobile-open');
  } else {
    sidebar.classList.toggle('collapsed');
    wrapper && wrapper.classList.toggle('expanded');
  }
}

// ─── HTML Escape ───
function escHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

// ─── Get form field value helper ───
function val(id) {
  const el = document.getElementById(id);
  return el ? el.value.trim() : '';
}

// ─── Auto-close mobile sidebar on nav click ───
document.addEventListener('DOMContentLoaded', function () {
  // Close sidebar on mobile when clicking outside
  document.addEventListener('click', function (e) {
    if (window.innerWidth <= 992) {
      const sidebar = document.getElementById('sidebar');
      const toggle = document.getElementById('sidebarToggle');
      if (sidebar && sidebar.classList.contains('mobile-open') &&
          !sidebar.contains(e.target) && e.target !== toggle) {
        sidebar.classList.remove('mobile-open');
      }
    }
  });

  // Mark active nav links
  const currentPath = window.location.pathname;
  document.querySelectorAll('.nav-item').forEach(item => {
    if (item.getAttribute('href') && item.getAttribute('href') === currentPath) {
      item.classList.add('active');
    }
  });
});
