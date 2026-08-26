// ═══════════════════════════════════════════
//  DigiWill — Main JS Utilities
// ═══════════════════════════════════════════

// Date display
document.addEventListener('DOMContentLoaded', () => {
  const dateEl = document.getElementById('currentDate');
  if (dateEl) {
    dateEl.textContent = new Date().toLocaleDateString('en-IN', {
      weekday:'short', year:'numeric', month:'short', day:'numeric'
    });
  }
});

// Sidebar toggle
function toggleSidebar() {
  document.getElementById('sidebar')?.classList.toggle('open');
}
document.addEventListener('click', (e) => {
  const sb = document.getElementById('sidebar');
  const tg = document.querySelector('.menu-toggle');
  if (sb && window.innerWidth <= 900 && sb.classList.contains('open')) {
    if (!sb.contains(e.target) && e.target !== tg) sb.classList.remove('open');
  }
});

// Toast
function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const icons = { success: '✓', error: '✗', info: 'ℹ' };
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<span style="font-weight:700;">${icons[type]||'ℹ'}</span> ${message}`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideIn 0.3s ease reverse';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// API helper
async function api(url, method = 'GET', data = null) {
  const options = { method, headers: { 'Content-Type': 'application/json' } };
  if (data) options.body = JSON.stringify(data);
  try {
    const res  = await fetch(url, options);
    const json = await res.json();
    if (!res.ok) throw new Error(json.message || json.error || 'Request failed');
    return json;
  } catch (err) { throw err; }
}

// Asset types config
const assetTypes = {
  bank:       { label:'Bank Account',        icon:'🏦', color:'#2563eb', bg:'rgba(37,99,235,0.08)'  },
  property:   { label:'Property/Real Estate',icon:'🏠', color:'#16a34a', bg:'rgba(22,163,74,0.08)'  },
  investment: { label:'Investment/Stocks',   icon:'📈', color:'#d97706', bg:'rgba(217,119,6,0.08)'  },
  crypto:     { label:'Cryptocurrency',      icon:'₿',  color:'#7c3aed', bg:'rgba(124,58,237,0.08)' },
  digital:    { label:'Digital Assets',      icon:'💾', color:'#0891b2', bg:'rgba(8,145,178,0.08)'  },
  vehicle:    { label:'Vehicle',             icon:'🚗', color:'#dc2626', bg:'rgba(220,38,38,0.08)'  },
  jewelry:    { label:'Jewelry/Valuables',   icon:'💎', color:'#d97706', bg:'rgba(217,119,6,0.08)'  },
  insurance:  { label:'Insurance Policy',    icon:'📋', color:'#16a34a', bg:'rgba(22,163,74,0.08)'  },
  other:      { label:'Other',               icon:'📦', color:'#6b7280', bg:'rgba(107,114,128,0.08)'},
};

const relationships  = ['Spouse','Son','Daughter','Father','Mother','Brother','Sister','Grandson','Granddaughter','Friend','Business Partner','Other'];
const idProofTypes   = ['Aadhaar Card','PAN Card','Passport','Voter ID','Driving License','Ration Card'];

// Format currency
function formatCurrency(amount) {
  if (!amount && amount !== 0) return '—';
  return new Intl.NumberFormat('en-IN', { style:'currency', currency:'INR', maximumFractionDigits:0 }).format(amount);
}

// Confirm delete dialog
function confirmDelete(message, onConfirm) {
  const overlay = document.createElement('div');
  overlay.className = 'modal-overlay active';
  overlay.innerHTML = `<div class="modal" style="max-width:360px;">
    <div style="text-align:center;padding:8px 0;">
      <div style="width:52px;height:52px;background:rgba(220,38,38,0.08);border-radius:50%;display:flex;align-items:center;justify-content:center;margin:0 auto 14px;font-size:22px;">🗑</div>
      <div class="modal-title" style="margin-bottom:8px;">Confirm Delete</div>
      <p style="color:var(--text-muted);font-size:13px;margin-bottom:22px;line-height:1.6;">${message}</p>
      <div style="display:flex;gap:8px;justify-content:center;">
        <button class="btn btn-outline" onclick="this.closest('.modal-overlay').remove()">Cancel</button>
        <button class="btn btn-danger" id="confirmBtn" style="background:#dc2626;color:#fff;border-color:#dc2626;">Delete</button>
      </div>
    </div>
  </div>`;
  document.body.appendChild(overlay);
  document.getElementById('confirmBtn').onclick = () => { overlay.remove(); onConfirm(); };
  overlay.addEventListener('click', (e) => { if (e.target === overlay) overlay.remove(); });
}

// Loading state
function setLoading(btn, loading) {
  if (loading) {
    btn.dataset.origText = btn.innerHTML;
    btn.innerHTML = '<span class="spinner"></span>';
    btn.disabled  = true;
  } else {
    btn.innerHTML = btn.dataset.origText || btn.innerHTML;
    btn.disabled  = false;
  }
}

// ─── Phone Validation ─────────────────────────────────
// Validates Indian phone numbers: 10 digits starting with 6-9
function validatePhoneNumber(phone) {
  if (!phone) return true; // Phone is optional
  const cleaned = phone.replace(/\D/g, ''); // Remove non-digits
  
  if (cleaned.length === 10) {
    // Must start with 6, 7, 8, or 9
    const firstDigit = parseInt(cleaned.charAt(0));
    return firstDigit >= 6 && firstDigit <= 9;
  }
  
  if (cleaned.length === 12 && cleaned.startsWith('91')) {
    // +91 format - check the digit after 91
    const firstDigit = parseInt(cleaned.charAt(2));
    return firstDigit >= 6 && firstDigit <= 9;
  }
  
  return false;
}

function formatPhoneNumber(phone) {
  if (!phone) return '';
  const cleaned = phone.replace(/\D/g, '');
  if (cleaned.length === 10) {
    return '+91 ' + cleaned.slice(0, 5) + ' ' + cleaned.slice(5);
  } else if (cleaned.length === 12 && cleaned.startsWith('91')) {
    const num = cleaned.slice(2);
    return '+91 ' + num.slice(0, 5) + ' ' + num.slice(5);
  }
  return phone;
}

function showPhoneValidationError(fieldId) {
  const field = document.getElementById(fieldId);
  if (!field) return;
  const errorEl = field.nextElementSibling;
  if (errorEl && errorEl.classList.contains('form-error')) {
    errorEl.style.display = 'block';
  } else {
    const error = document.createElement('div');
    error.className = 'form-error';
    error.textContent = 'Please enter a valid 10-digit phone number';
    error.style.display = 'block';
    error.style.color = '#dc2626';
    error.style.fontSize = '12px';
    error.style.marginTop = '4px';
    field.parentNode.insertBefore(error, field.nextSibling);
  }
  field.style.borderColor = '#dc2626';
}

function clearPhoneValidationError(fieldId) {
  const field = document.getElementById(fieldId);
  if (!field) return;
  const errorEl = field.nextElementSibling;
  if (errorEl && errorEl.classList.contains('form-error')) {
    errorEl.style.display = 'none';
  }
  field.style.borderColor = '';
}

// ─── Password Toggle ──────────────────────────────────
function togglePasswordVisibility(fieldId, toggleBtn) {
  const field = document.getElementById(fieldId);
  if (!field) return;
  
  if (field.type === 'password') {
    field.type = 'text';
  } else {
    field.type = 'password';
  }
}

// ─── Email Validation ──────────────────────────────────
function validateEmail(email) {
  if (!email) return true;
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
}

function showEmailValidationError(fieldId) {
  const field = document.getElementById(fieldId);
  if (!field) return;
  const errorEl = field.nextElementSibling;
  if (errorEl && errorEl.classList.contains('form-error')) {
    errorEl.style.display = 'block';
  } else {
    const error = document.createElement('div');
    error.className = 'form-error';
    error.textContent = 'Please enter a valid email address';
    error.style.display = 'block';
    error.style.color = '#dc2626';
    error.style.fontSize = '12px';
    error.style.marginTop = '4px';
    field.parentNode.insertBefore(error, field.nextSibling);
  }
  field.style.borderColor = '#dc2626';
}

function clearEmailValidationError(fieldId) {
  const field = document.getElementById(fieldId);
  if (!field) return;
  const errorEl = field.nextElementSibling;
  if (errorEl && errorEl.classList.contains('form-error')) {
    errorEl.style.display = 'none';
  }
  field.style.borderColor = '';
}

function attachEmailValidation(fieldId) {
  const field = document.getElementById(fieldId);
  if (!field) return;
  field.addEventListener('blur', () => {
    const val = field.value.trim();
    if (val && !validateEmail(val)) showEmailValidationError(fieldId);
    else clearEmailValidationError(fieldId);
  });
  field.addEventListener('input', () => {
    clearEmailValidationError(fieldId);
  });
}

document.addEventListener('DOMContentLoaded', () => {
  ['email', 'nomEmail', 'pfEmail', 'executorEmail'].forEach(id => {
    attachEmailValidation(id);
  });
});

// ─── Date of Birth Validation ─────────────────────────
function validateDateOfBirth(fieldId) {
  const field = document.getElementById(fieldId);
  if (!field) return;
  
  field.addEventListener('change', () => {
    const dateValue = field.value;
    if (!dateValue) return;
    
    const [year, month, day] = dateValue.split('-');
    
    // Limit year to 4 digits (0000-9999)
    if (year && year.length > 4) {
      const correctedYear = year.slice(0, 4);
      field.value = `${correctedYear}-${month}-${day}`;
    }
    
    // Validate year is not in future
    const today = new Date();
    const selectedDate = new Date(dateValue);
    if (selectedDate > today) {
      field.value = '';
      showToast('Date cannot be in the future', 'error');
    }
  });
}

// Initialize date validation on all DOB fields
document.addEventListener('DOMContentLoaded', () => {
  ['date_of_birth', 'nomDob', 'pfDob'].forEach(fieldId => {
    if (document.getElementById(fieldId)) {
      validateDateOfBirth(fieldId);
    }
  });
});



// ─── Notifications ────────────────────────────────────
async function loadNotifications() {
  try {
    const data  = await api('/api/notifications');
    const badge = document.getElementById('notifBadge');
    const list  = document.getElementById('notifList');
    if (!badge || !list) return;
    if (data.unread > 0) {
      badge.textContent    = data.unread > 9 ? '9+' : data.unread;
      badge.style.display  = 'flex';
    } else {
      badge.style.display = 'none';
    }
    if (!data.notifications || data.notifications.length === 0) {
      list.innerHTML = `<div style="padding:24px;text-align:center;color:var(--text-muted);font-size:13px;">No notifications yet</div>`;
      return;
    }
    const colors = { success:'var(--green)', error:'var(--red)', info:'var(--blue)', warning:'var(--amber)' };
    const icons  = { success:'✓', error:'✗', info:'ℹ', warning:'⚠' };
    list.innerHTML = data.notifications.map(n => {
      const col = colors[n.type] || colors.info;
      const ico = icons[n.type]  || icons.info;
      return `<div style="padding:12px 16px;border-bottom:1px solid var(--border);${n.is_read?'':'background:#fafbff;'}">
        <div style="display:flex;align-items:flex-start;gap:10px;">
          <div style="width:24px;height:24px;border-radius:50%;background:${col}18;color:${col};display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;flex-shrink:0;margin-top:1px;">${ico}</div>
          <div style="flex:1;">
            <div style="font-size:13px;font-weight:${n.is_read?'500':'700'};color:var(--text-primary);margin-bottom:2px;">${n.title}</div>
            <div style="font-size:12px;color:var(--text-secondary);line-height:1.5;">${n.message}</div>
            <div style="font-size:11px;color:var(--text-muted);margin-top:3px;">${n.created_at}</div>
          </div>
        </div>
      </div>`;
    }).join('');
  } catch(e) { /* silent */ }
}

function toggleNotifPanel() {
  const panel = document.getElementById('notifPanel');
  if (!panel) return;
  const isOpen = panel.style.display !== 'none';
  panel.style.display = isOpen ? 'none' : 'block';
  if (!isOpen) {
    loadNotifications();
    markAllRead();
  }
}

async function markAllRead() {
  try {
    await api('/api/notifications/read', 'POST');
    const badge = document.getElementById('notifBadge');
    if (badge) badge.style.display = 'none';
    loadNotifications();
  } catch(e) {}
}

document.addEventListener('click', (e) => {
  const panel = document.getElementById('notifPanel');
  const btn   = document.getElementById('notifBtn');
  if (panel && btn && !btn.contains(e.target) && !panel.contains(e.target)) {
    panel.style.display = 'none';
  }
});

if (document.getElementById('notifBadge')) {
  loadNotifications();
  setInterval(loadNotifications, 30000);
}
