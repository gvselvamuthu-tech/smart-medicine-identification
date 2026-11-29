// Smart Medicine Identification - Main App JS
// Universal Client Interactions, LocalStorage Sync & Accessibility

document.addEventListener('DOMContentLoaded', function () {
  // 1. Language Preference LocalStorage Sync (English, Tamil & Hindi)
  const currentHtmlLang = document.documentElement.lang || 'en';
  const savedLang = localStorage.getItem('med_lang');

  // If localStorage has a preferred language and it's not the current page lang, and no explicit URL parameter was provided
  const urlParams = new URLSearchParams(window.location.search);
  if (savedLang && ['en', 'ta', 'hi'].includes(savedLang) && savedLang !== currentHtmlLang && !urlParams.has('lang')) {
    window.location.href = `/set-language/${savedLang}`;
    return;
  }

  // Intercept language switcher clicks to save to localStorage
  document.querySelectorAll('.lang-switch-item').forEach(link => {
    link.addEventListener('click', function (e) {
      const selected = this.getAttribute('data-lang');
      if (selected) {
        localStorage.setItem('med_lang', selected);
      }
    });
  });

  // 3. Autocomplete Search Bar with Online Image Thumbnail
  const searchInputs = document.querySelectorAll('.medicine-autocomplete-input');
  searchInputs.forEach(input => {
    const wrapper = input.closest('.search-box-wrapper');
    if (!wrapper) return;

    let dropdown = wrapper.querySelector('.autocomplete-results');
    if (!dropdown) {
      dropdown = document.createElement('div');
      dropdown.className = 'autocomplete-results list-group shadow-lg position-absolute w-100 mt-1';
      dropdown.style.zIndex = '1050';
      dropdown.style.maxHeight = '360px';
      dropdown.style.overflowY = 'auto';
      dropdown.style.display = 'none';
      wrapper.style.position = 'relative';
      wrapper.appendChild(dropdown);
    }

    let debounceTimer;
    input.addEventListener('input', function () {
      const q = this.value.trim();
      clearTimeout(debounceTimer);
      if (q.length < 2) {
        dropdown.style.display = 'none';
        dropdown.innerHTML = '';
        return;
      }

      debounceTimer = setTimeout(() => {
        fetch(`/api/autocomplete?q=${encodeURIComponent(q)}`)
          .then(res => res.json())
          .then(data => {
            dropdown.innerHTML = '';
            if (data.length === 0) {
              dropdown.style.display = 'none';
              return;
            }

            data.forEach(item => {
              const link = document.createElement('a');
              link.href = item.url;
              link.className = 'list-group-item list-group-item-action d-flex align-items-center py-2 px-3 gap-2';
              
              const imgHtml = item.image_url
                ? `<img src="${item.image_url}" alt="${item.name}" class="rounded border" style="width: 44px; height: 44px; object-fit: contain;" onerror="this.onerror=null; this.src=''; this.className='d-none';">`
                : `<div class="rounded bg-light border d-flex align-items-center justify-content-center text-teal" style="width: 44px; height: 44px;"><i class="bi bi-capsule fs-5"></i></div>`;

              link.innerHTML = `
                <div class="flex-shrink-0">${imgHtml}</div>
                <div class="flex-grow-1 overflow-hidden">
                  <div class="fw-bold text-dark text-truncate">${item.name}</div>
                  <small class="text-muted text-truncate d-block">${item.generic} • ${item.dosage_form} ${item.strength}</small>
                </div>
                <span class="badge bg-light text-teal border flex-shrink-0"><i class="bi bi-chevron-right"></i></span>
              `;
              dropdown.appendChild(link);
            });
            dropdown.style.display = 'block';
          })
          .catch(() => {
            dropdown.style.display = 'none';
          });
      }, 200);
    });

    // Close on outside click
    document.addEventListener('click', function (e) {
      if (!wrapper.contains(e.target)) {
        dropdown.style.display = 'none';
      }
    });
  });

  // 4. Client-side Search History in LocalStorage (No login needed)
  function recordSearchQuery(query) {
    if (!query) return;
    const clean = query.trim();
    if (clean.length < 2) return;
    try {
      let recent = JSON.parse(localStorage.getItem('med_recent_searches') || '[]');
      recent = recent.filter(item => item.toLowerCase() !== clean.toLowerCase());
      recent.unshift(clean);
      if (recent.length > 8) recent = recent.slice(0, 8);
      localStorage.setItem('med_recent_searches', JSON.stringify(recent));
    } catch (e) {}
  }

  // Intercept search form submissions to save history locally
  const searchForms = document.querySelectorAll('form[action*="/medicine/search"]');
  searchForms.forEach(form => {
    form.addEventListener('submit', function () {
      const qInput = form.querySelector('input[name="q"]');
      if (qInput && qInput.value) {
        recordSearchQuery(qInput.value);
      }
    });
  });

  // Render recent searches from localStorage on home page if available
  const recentChipsContainer = document.getElementById('recent-search-chips');
  if (recentChipsContainer) {
    try {
      const stored = JSON.parse(localStorage.getItem('med_recent_searches') || '[]');
      if (stored.length > 0) {
        // Merge with existing chips
        const existingTerms = Array.from(recentChipsContainer.querySelectorAll('a')).map(a => a.textContent.trim());
        stored.forEach(term => {
          if (!existingTerms.includes(term)) {
            const chip = document.createElement('a');
            chip.href = `/medicine/search?q=${encodeURIComponent(term)}`;
            chip.className = 'btn btn-sm btn-white border rounded-pill shadow-sm text-dark px-3';
            chip.innerHTML = `<i class="bi bi-search me-1 text-teal"></i>${term}`;
            recentChipsContainer.prepend(chip);
          }
        });
      }
    } catch (e) {}
  }

  // 5. Auto-dismiss alerts after 6 seconds
  const autoAlerts = document.querySelectorAll('.alert-dismissible');
  autoAlerts.forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 6000);
  });

  // 6. Left Sidebar Hamburger Menu Controls
  const sidebarToggleBtn = document.getElementById('sidebar-toggle-btn');
  const sidebarCloseBtn = document.getElementById('sidebar-close-btn');
  const appSidebar = document.getElementById('app-sidebar');
  const sidebarOverlay = document.getElementById('sidebar-overlay');

  function openSidebar() {
    if (!appSidebar || !sidebarOverlay) return;
    appSidebar.classList.add('open');
    sidebarOverlay.classList.add('active');
    appSidebar.setAttribute('aria-hidden', 'false');
    if (sidebarToggleBtn) sidebarToggleBtn.setAttribute('aria-expanded', 'true');
    document.body.classList.add('sidebar-open');
  }

  function closeSidebar() {
    if (!appSidebar || !sidebarOverlay) return;
    appSidebar.classList.remove('open');
    sidebarOverlay.classList.remove('active');
    appSidebar.setAttribute('aria-hidden', 'true');
    if (sidebarToggleBtn) sidebarToggleBtn.setAttribute('aria-expanded', 'false');
    document.body.classList.remove('sidebar-open');
  }

  if (sidebarToggleBtn) {
    sidebarToggleBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      if (appSidebar && appSidebar.classList.contains('open')) {
        closeSidebar();
      } else {
        openSidebar();
      }
    });
  }

  if (sidebarCloseBtn) {
    sidebarCloseBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      closeSidebar();
    });
  }

  if (sidebarOverlay) {
    sidebarOverlay.addEventListener('click', function () {
      closeSidebar();
    });
  }

  // Close sidebar when clicking a nav item
  document.querySelectorAll('.sidebar-nav-item').forEach(link => {
    link.addEventListener('click', function () {
      closeSidebar();
    });
  });

  // Close on Escape key press
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && appSidebar && appSidebar.classList.contains('open')) {
      closeSidebar();
    }
  });

  // Touch gesture support: swipe left to close sidebar
  let touchStartX = 0;
  let touchEndX = 0;

  if (appSidebar) {
    appSidebar.addEventListener('touchstart', function (e) {
      touchStartX = e.changedTouches[0].screenX;
    }, { passive: true });

    appSidebar.addEventListener('touchend', function (e) {
      touchEndX = e.changedTouches[0].screenX;
      if (touchStartX - touchEndX > 50) {
        // Swiped left
        closeSidebar();
      }
    }, { passive: true });
  }
});
