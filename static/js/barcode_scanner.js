// Smart Medicine Identification - Barcode Scanner Controller

document.addEventListener('DOMContentLoaded', function () {
  const manualInput = document.getElementById('barcode-manual-input');
  const btnVerify = document.getElementById('btn-verify-barcode');
  const resultBox = document.getElementById('barcode-result-box');
  const errorBox = document.getElementById('barcode-error-box');
  const scannerContainer = document.getElementById('barcode-reader');

  // Get CSRF Token
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfMeta ? csrfMeta.getAttribute('content') : '';

  let html5QrcodeScanner = null;
  let isProcessing = false;

  function lookupBarcode(code) {
    if (!code || isProcessing) return;
    isProcessing = true;

    if (errorBox) errorBox.classList.add('d-none');
    if (resultBox) resultBox.classList.add('d-none');

    fetch('/scanner/barcode/lookup', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken
      },
      body: JSON.stringify({ barcode: code })
    })
      .then(res => res.json().then(data => ({ status: res.status, data })))
      .then(({ status, data }) => {
        isProcessing = false;
        if (status === 200 && data.found) {
          // Play subtle beep if supported
          try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = ctx.createOscillator();
            osc.frequency.setValueAtTime(800, ctx.currentTime);
            osc.connect(ctx.destination);
            osc.start();
            osc.stop(ctx.currentTime + 0.15);
          } catch (e) {}

          if (resultBox) {
            resultBox.innerHTML = `
              <div class="alert alert-success d-flex align-items-center justify-content-between p-3">
                <div>
                  <strong>Found: ${data.name}</strong>
                  <p class="mb-0 text-muted">Redirecting to details...</p>
                </div>
                <a href="${data.url}" class="btn btn-success fw-bold">View Now</a>
              </div>
            `;
            resultBox.classList.remove('d-none');
          }
          // Redirect to medicine details
          setTimeout(() => {
            window.location.href = data.url;
          }, 800);
        } else {
          showNotFoundError(data.message || "Medicine details not found. Please verify the barcode or search by medicine name.");
        }
      })
      .catch(err => {
        isProcessing = false;
        showNotFoundError("Medicine details not found. Please verify the barcode or search by medicine name.");
      });
  }

  function showNotFoundError(msg) {
    if (errorBox) {
      errorBox.textContent = msg;
      errorBox.classList.remove('d-none');
      errorBox.scrollIntoView({ behavior: 'smooth' });
    }
  }

  // Manual entry submission
  if (btnVerify && manualInput) {
    btnVerify.addEventListener('click', () => {
      const val = manualInput.value.trim();
      if (val) {
        lookupBarcode(val);
      }
    });

    manualInput.addEventListener('keypress', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        const val = manualInput.value.trim();
        if (val) {
          lookupBarcode(val);
        }
      }
    });
  }

  // Initialize html5-qrcode scanner if library is loaded and element exists
  if (scannerContainer && typeof Html5Qrcode !== 'undefined') {
    try {
      const html5QrCode = new Html5Qrcode("barcode-reader");
      const config = {
        fps: 10,
        qrbox: { width: 280, height: 180 },
        aspectRatio: 1.5
      };

      html5QrCode.start(
        { facingMode: "environment" },
        config,
        (decodedText, decodedResult) => {
          // Detected successfully
          lookupBarcode(decodedText);
        },
        (errorMessage) => {
          // Frame by frame scan failure - ignore silently
        }
      ).catch(err => {
        console.warn("Camera start failed, showing manual input fallback:", err);
        const notice = document.getElementById('camera-permission-notice');
        if (notice) notice.classList.remove('d-none');
      });
    } catch (e) {
      console.warn("Scanner initialization skipped:", e);
    }
  }
});
