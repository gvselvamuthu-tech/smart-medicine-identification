// Smart Medicine Identification - Photo Scanner & OCR Controller

document.addEventListener('DOMContentLoaded', function () {
  const video = document.getElementById('camera-stream');
  const canvas = document.getElementById('capture-canvas');
  const btnCapture = document.getElementById('btn-capture');
  const btnSwitchCam = document.getElementById('btn-switch-cam');
  const fileInput = document.getElementById('photo-upload-input');
  const loadingIndicator = document.getElementById('scanner-loading');
  const resultsContainer = document.getElementById('scanner-results');
  const emptyErrorContainer = document.getElementById('scanner-empty-error');
  const previewImage = document.getElementById('captured-preview');
  const chipsContainer = document.getElementById('ocr-chips');
  const matchesList = document.getElementById('ocr-matches-list');
  const editNameInput = document.getElementById('edit-medicine-name');
  const btnConfirmSearch = document.getElementById('btn-confirm-search');
  const stepTracker = document.getElementById('step-tracker');

  let currentStream = null;
  let useFacingMode = 'environment'; // Back camera by default on phones

  // Get CSRF Token
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfMeta ? csrfMeta.getAttribute('content') : '';

  // Start Camera
  async function startCamera() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      handleCameraUnavailable("Camera API is not supported on this browser or device.");
      return;
    }

    if (currentStream) {
      currentStream.getTracks().forEach(track => track.stop());
    }

    try {
      const constraints = {
        video: {
          facingMode: { ideal: useFacingMode },
          width: { ideal: 1280 },
          height: { ideal: 720 }
        }
      };
      currentStream = await navigator.mediaDevices.getUserMedia(constraints);
      if (video) {
        video.srcObject = currentStream;
        video.play();
      }
    } catch (err) {
      console.warn("Could not start camera:", err);
      handleCameraUnavailable("Camera access was blocked or is unavailable. You can upload a photo below.");
    }
  }

  function handleCameraUnavailable(message) {
    const errorBox = document.getElementById('camera-notice');
    if (errorBox) {
      errorBox.textContent = message;
      errorBox.classList.remove('d-none');
    }
    if (btnCapture) btnCapture.disabled = true;
    if (btnSwitchCam) btnSwitchCam.classList.add('d-none');
  }

  if (video) {
    startCamera();
  }

  // Switch camera (front/back)
  if (btnSwitchCam) {
    btnSwitchCam.addEventListener('click', () => {
      useFacingMode = (useFacingMode === 'environment') ? 'user' : 'environment';
      startCamera();
    });
  }

  // Set Step
  function setStep(stepNum) {
    if (!stepTracker) return;
    const steps = stepTracker.querySelectorAll('.step-card');
    steps.forEach((s, idx) => {
      s.classList.toggle('active', idx + 1 === stepNum);
    });
  }

  // Trigger OCR analysis with base64 data
  function sendImageData(payload) {
    setStep(2);
    if (loadingIndicator) loadingIndicator.classList.remove('d-none');
    if (resultsContainer) resultsContainer.classList.add('d-none');
    if (emptyErrorContainer) emptyErrorContainer.classList.add('d-none');

    fetch('/scanner/photo/analyze', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken
      },
      body: JSON.stringify(payload)
    })
      .then(res => res.json())
      .then(data => {
        if (loadingIndicator) loadingIndicator.classList.add('d-none');
        renderResults(data);
      })
      .catch(err => {
        if (loadingIndicator) loadingIndicator.classList.add('d-none');
        renderEmptyState();
      });
  }

  // Trigger OCR analysis with FormData (file upload)
  function sendImageFile(file) {
    setStep(2);
    if (loadingIndicator) loadingIndicator.classList.remove('d-none');
    if (resultsContainer) resultsContainer.classList.add('d-none');
    if (emptyErrorContainer) emptyErrorContainer.classList.add('d-none');

    const formData = new FormData();
    formData.append('image', file);

    fetch('/scanner/photo/analyze', {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrfToken
      },
      body: formData
    })
      .then(res => res.json())
      .then(data => {
        if (loadingIndicator) loadingIndicator.classList.add('d-none');
        renderResults(data);
      })
      .catch(err => {
        if (loadingIndicator) loadingIndicator.classList.add('d-none');
        renderEmptyState();
      });
  }

  // Capture Button Handler
  if (btnCapture && video && canvas) {
    btnCapture.addEventListener('click', () => {
      if (!video.videoWidth) return;
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      const dataUrl = canvas.toDataURL('image/jpeg', 0.85);

      if (previewImage) {
        previewImage.src = dataUrl;
        previewImage.classList.remove('d-none');
      }

      sendImageData({ image_base64: dataUrl });
    });
  }

  // File Upload Handler
  if (fileInput) {
    fileInput.addEventListener('change', function () {
      if (this.files && this.files[0]) {
        const file = this.files[0];
        const reader = new FileReader();
        reader.onload = function (e) {
          if (previewImage) {
            previewImage.src = e.target.result;
            previewImage.classList.remove('d-none');
          }
        };
        reader.readAsDataURL(file);
        sendImageFile(file);
      }
    });
  }

  // Render Successful OCR Results
  function renderResults(data) {
    setStep(3);
    const hasCandidates = data.candidates && data.candidates.length > 0;
    const hasMatches = data.matches && data.matches.length > 0;

    if (!hasCandidates && !hasMatches) {
      renderEmptyState();
      return;
    }

    if (resultsContainer) resultsContainer.classList.remove('d-none');
    if (emptyErrorContainer) emptyErrorContainer.classList.add('d-none');

    // Populate Tappable Chips
    if (chipsContainer) {
      chipsContainer.innerHTML = '';
      if (hasCandidates) {
        data.candidates.forEach((name, idx) => {
          const chip = document.createElement('button');
          chip.type = 'button';
          chip.className = `btn med-chip ${idx === 0 ? 'active' : ''}`;
          chip.textContent = name;
          chip.addEventListener('click', () => {
            chipsContainer.querySelectorAll('.med-chip').forEach(c => c.classList.remove('active'));
            chip.classList.add('active');
            if (editNameInput) editNameInput.value = name;
          });
          chipsContainer.appendChild(chip);
        });

        // Pre-fill input with first candidate
        if (editNameInput) editNameInput.value = data.candidates[0];
      }
    }

    // Populate Matched Medicine Cards
    if (matchesList) {
      matchesList.innerHTML = '';
      if (hasMatches) {
        data.matches.forEach(item => {
          const cardCol = document.createElement('div');
          cardCol.className = 'col-md-6 mb-3';
          cardCol.innerHTML = `
            <div class="card h-100 shadow-sm border-teal p-3">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <div>
                  <h5 class="fw-bold text-teal mb-0">${item.name}</h5>
                  <small class="text-muted">${item.generic} • ${item.dosage_form} ${item.strength}</small>
                </div>
                <span class="badge bg-success">${item.confidence}% Match</span>
              </div>
              <div class="mt-auto pt-2">
                <a href="${item.url}" class="btn btn-teal w-100 fw-bold">
                  <i class="bi bi-eye me-1"></i> View Safe Details
                </a>
              </div>
            </div>
          `;
          matchesList.appendChild(cardCol);
        });
      }
    }

    // Scroll results into view
    resultsContainer.scrollIntoView({ behavior: 'smooth' });
  }

  // Render Friendly Empty / Error State
  function renderEmptyState() {
    setStep(1);
    if (resultsContainer) resultsContainer.classList.add('d-none');
    if (emptyErrorContainer) emptyErrorContainer.classList.remove('d-none');
    emptyErrorContainer.scrollIntoView({ behavior: 'smooth' });
  }

  // Confirm / Search Button
  if (btnConfirmSearch && editNameInput) {
    btnConfirmSearch.addEventListener('click', () => {
      const q = editNameInput.value.trim();
      if (q) {
        window.location.href = `/medicine/search?q=${encodeURIComponent(q)}`;
      }
    });
  }

  // Cleanup camera stream when navigating away
  window.addEventListener('beforeunload', () => {
    if (currentStream) {
      currentStream.getTracks().forEach(track => track.stop());
    }
  });
});
