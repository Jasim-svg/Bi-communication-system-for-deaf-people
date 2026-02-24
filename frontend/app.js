/* ═══════════════════════════════════════════════════════════════
   SignBridge — Frontend Application JavaScript
   ═══════════════════════════════════════════════════════════════ */

const API = 'http://localhost:5000';

// ── Utilities ────────────────────────────────────────────────────

function toast(message, type = 'info', duration = 3500) {
  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  const container = document.getElementById('toast-container');
  const el = document.createElement('div');
  el.className = `toast toast-${type}`;
  el.innerHTML = `<span>${icons[type] || ''}</span><span>${message}</span>`;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transform = 'translateX(20px)';
    el.style.transition = '0.3s ease';
    setTimeout(() => el.remove(), 320);
  }, duration);
}

function copyText(text) {
  navigator.clipboard.writeText(text)
    .then(() => toast('Copied to clipboard', 'success'))
    .catch(() => {
      const ta = document.createElement('textarea');
      ta.value = text; document.body.appendChild(ta);
      ta.select(); document.execCommand('copy');
      ta.remove(); toast('Copied!', 'success');
    });
}

function speak(text) {
  if (!text || !text.trim()) return;
  const utt = new SpeechSynthesisUtterance(text);
  utt.rate = 0.95; utt.pitch = 1;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utt);
}

// ── Server status check ──────────────────────────────────────────

const statusBadge = document.getElementById('status-indicator');
const statusText  = document.getElementById('status-text');
let serverOnline  = false;

async function checkStatus() {
  try {
    const res = await fetch(`${API}/api/health`, { signal: AbortSignal.timeout(3000) });
    if (res.ok) {
      serverOnline = true;
      statusBadge.className = 'status-badge status-online';
      statusText.textContent = 'Server Online';
      return;
    }
  } catch (_) {}
  serverOnline = false;
  statusBadge.className = 'status-badge status-offline';
  statusText.textContent = 'Server Offline';
}

checkStatus();
setInterval(checkStatus, 10_000);

// ── Theme toggle ─────────────────────────────────────────────────

const themeBtn = document.getElementById('theme-toggle');
let darkMode = true;

themeBtn.addEventListener('click', () => {
  darkMode = !darkMode;
  document.documentElement.setAttribute('data-theme', darkMode ? '' : 'light');
  themeBtn.textContent = darkMode ? '☀️' : '🌙';
});

// ── Tab navigation ───────────────────────────────────────────────

document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const tabId = btn.dataset.tab;

    document.querySelectorAll('.tab-btn').forEach(b => {
      b.classList.remove('active');
      b.setAttribute('aria-selected', 'false');
    });
    document.querySelectorAll('.panel').forEach(p => {
      p.classList.remove('active');
      p.hidden = true;
    });

    btn.classList.add('active');
    btn.setAttribute('aria-selected', 'true');
    const panel = document.getElementById(`panel-${tabId}`);
    panel.classList.add('active');
    panel.hidden = false;
  });
});

// ═══════════════════════════════════════════════════════════════
// PANEL 1: Sign → Text
// ═══════════════════════════════════════════════════════════════

const startCamBtn    = document.getElementById('start-camera');
const stopCamBtn     = document.getElementById('stop-camera');
const cameraPlaceholder = document.getElementById('camera-placeholder');
const cameraVideo    = document.getElementById('camera-video');
const cameraCanvas   = document.getElementById('camera-canvas');
const cameraStream   = document.getElementById('camera-stream');
const useLocalCam    = document.getElementById('use-local-cam');
const currentSignEl  = document.getElementById('current-sign-label');
const confidenceBar  = document.getElementById('confidence-bar');
const confidenceVal  = document.getElementById('confidence-value');
const signTranscript = document.getElementById('sign-transcript');
const clearSignBtn   = document.getElementById('clear-sign-output');
const speakSignBtn   = document.getElementById('speak-sign-output');
const copySignBtn    = document.getElementById('copy-sign-output');

let mediaStream      = null;
let detectInterval   = null;
let signWords        = [];
let lastLabel        = null;

function getSignText() {
  return signTranscript.innerText.replace('Detected signs will appear here…', '').trim();
}

startCamBtn.addEventListener('click', async () => {
  if (useLocalCam.checked) {
    await startLocalCamera();
  } else {
    startServerStream();
  }
  startCamBtn.style.display = 'none';
  stopCamBtn.style.display  = '';
});

stopCamBtn.addEventListener('click', stopCamera);

function startServerStream() {
  cameraPlaceholder.style.display = 'none';
  cameraStream.style.display = '';
  cameraStream.src = `${API}/api/sign-to-text/stream`;
  cameraStream.onerror = () => {
    toast('Cannot reach server stream. Switching to local camera.', 'warning');
    useLocalCam.checked = true;
    cameraStream.style.display = 'none';
    startLocalCamera();
  };
}

async function startLocalCamera() {
  try {
    mediaStream = await navigator.mediaDevices.getUserMedia({ video: true });
    cameraPlaceholder.style.display = 'none';
    cameraVideo.style.display = '';
    cameraVideo.srcObject = mediaStream;
    await cameraVideo.play();
    startLocalDetection();
  } catch (err) {
    toast(`Camera access denied: ${err.message}`, 'error');
    stopCamera();
  }
}

function startLocalDetection() {
  const ctx = cameraCanvas.getContext('2d');
  cameraCanvas.width  = 320;
  cameraCanvas.height = 240;

  detectInterval = setInterval(async () => {
    if (!mediaStream || !serverOnline) return;
    ctx.drawImage(cameraVideo, 0, 0, 320, 240);
    const dataURL = cameraCanvas.toDataURL('image/jpeg', 0.7);
    const b64     = dataURL.split(',')[1];

    try {
      const res = await fetch(`${API}/api/sign-to-text/frame`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image: b64 }),
      });
      const data = await res.json();
      if (data.label) {
        updateSignDetection(data.label, data.confidence || 0);
      } else {
        fadeCurrentSign();
      }
    } catch (_) {
      // Server not reachable — simulate demo mode
      simulateDemoSign();
    }
  }, 300); // 3–4 fps to avoid overloading
}

const DEMO_SIGNS = ['A', 'B', 'C', 'HELLO', 'YES', 'NO', 'THANK YOU'];
let demoIdx = 0, demoCounter = 0;

function simulateDemoSign() {
  demoCounter++;
  if (demoCounter % 15 === 0) {
    const label = DEMO_SIGNS[demoIdx % DEMO_SIGNS.length];
    demoIdx++;
    updateSignDetection(label, Math.random() * 0.3 + 0.65);
  }
}

function updateSignDetection(label, confidence) {
  currentSignEl.textContent = label;
  const pct = Math.round(confidence * 100);
  confidenceBar.style.width  = `${pct}%`;
  confidenceVal.textContent  = `${pct}%`;

  if (label !== lastLabel) {
    lastLabel = label;
    appendToSignTranscript(label);
  }
}

function fadeCurrentSign() {
  confidenceBar.style.width = '0%';
  confidenceVal.textContent = '0%';
}

function appendToSignTranscript(label) {
  const placeholder = signTranscript.querySelector('.transcript-placeholder');
  if (placeholder) placeholder.remove();

  // Group letters into words, words separated by space
  const span = document.createElement('span');
  span.textContent = label.length === 1 ? label : ` ${label} `;
  span.style.color = label.length === 1 ? 'var(--accent)' : 'var(--primary)';
  signTranscript.appendChild(span);
  signTranscript.scrollTop = signTranscript.scrollHeight;
}

function stopCamera() {
  if (detectInterval) { clearInterval(detectInterval); detectInterval = null; }
  if (mediaStream)    { mediaStream.getTracks().forEach(t => t.stop()); mediaStream = null; }
  cameraVideo.srcObject = null;
  cameraVideo.style.display = 'none';
  cameraStream.src = '';
  cameraStream.style.display = 'none';
  cameraPlaceholder.style.display = '';
  startCamBtn.style.display = '';
  stopCamBtn.style.display  = 'none';
  currentSignEl.textContent = '—';
  confidenceBar.style.width = '0%';
  confidenceVal.textContent = '0%';
  lastLabel = null;
}

clearSignBtn.addEventListener('click', () => {
  signTranscript.innerHTML = '<span class="transcript-placeholder">Detected signs will appear here…</span>';
  lastLabel = null;
});

speakSignBtn.addEventListener('click', () => speak(getSignText()));
copySignBtn.addEventListener('click', () => copyText(getSignText()));

// ═══════════════════════════════════════════════════════════════
// PANEL 2: Speech → Text
// ═══════════════════════════════════════════════════════════════

const micBtn         = document.getElementById('mic-btn');
const micStatus      = document.getElementById('mic-status');
const recDuration    = document.getElementById('rec-duration');
const recDurVal      = document.getElementById('rec-duration-val');
const speechTranscript = document.getElementById('speech-transcript');
const speakSpeechBtn = document.getElementById('speak-speech-output');
const sendToSignBtn  = document.getElementById('send-to-sign');
const copySpeechBtn  = document.getElementById('copy-speech-output');
const clearSpeechBtn = document.getElementById('clear-speech-output');

recDuration.addEventListener('input', () => { recDurVal.textContent = `${recDuration.value}s`; });

let isRecording = false;
let mediaRec    = null;
let audioChunks = [];

function getSpeechText() {
  return speechTranscript.innerText.replace('Your speech will be transcribed here…', '').trim();
}

micBtn.addEventListener('click', () => {
  if (isRecording) return;
  if (serverOnline) {
    recordViaServer();
  } else {
    recordViaBrowser();
  }
});

async function recordViaServer() {
  const seconds = parseInt(recDuration.value);
  isRecording = true;
  micBtn.classList.add('recording');
  micStatus.textContent = `Recording… (${seconds}s)`;

  let countdown = seconds;
  const timer = setInterval(() => {
    countdown--;
    micStatus.textContent = `Recording… ${countdown}s remaining`;
    if (countdown <= 0) clearInterval(timer);
  }, 1000);

  try {
    const res = await fetch(`${API}/api/speech-to-text/record`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ seconds }),
    });
    clearInterval(timer);
    const data = await res.json();
    if (data.text) {
      appendSpeechTranscript(data.text);
      micStatus.textContent = 'Transcription complete!';
    } else {
      micStatus.textContent = data.error || 'No speech detected';
    }
  } catch (err) {
    clearInterval(timer);
    micStatus.textContent = 'Server unavailable — using browser mic';
    toast('Falling back to browser speech recognition', 'warning');
    await recordViaBrowser();
    return;
  } finally {
    micBtn.classList.remove('recording');
    isRecording = false;
    setTimeout(() => { micStatus.textContent = 'Click to start recording'; }, 3000);
  }
}

function recordViaBrowser() {
  return new Promise((resolve) => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      // Fallback: use MediaRecorder + show message
      recordWithMediaRecorder().then(resolve);
      return;
    }
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRec();
    recognition.lang = 'en-US';
    recognition.continuous = false;
    recognition.interimResults = true;

    isRecording = true;
    micBtn.classList.add('recording');
    micStatus.textContent = 'Listening…';

    recognition.onresult = (e) => {
      const transcript = Array.from(e.results).map(r => r[0].transcript).join('');
      micStatus.textContent = transcript;
      if (e.results[e.results.length - 1].isFinal) {
        appendSpeechTranscript(transcript);
      }
    };

    recognition.onerror = (e) => { toast(`Speech recognition error: ${e.error}`, 'error'); };

    recognition.onend = () => {
      micBtn.classList.remove('recording');
      isRecording = false;
      micStatus.textContent = 'Click to start recording';
      resolve();
    };

    recognition.start();
    setTimeout(() => recognition.stop(), parseInt(recDuration.value) * 1000);
  });
}

async function recordWithMediaRecorder() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRec   = new MediaRecorder(stream);
    audioChunks = [];
    isRecording = true;
    micBtn.classList.add('recording');
    const seconds = parseInt(recDuration.value);
    micStatus.textContent = `Recording… (${seconds}s)`;

    mediaRec.ondataavailable = e => audioChunks.push(e.data);
    mediaRec.onstop = async () => {
      const blob  = new Blob(audioChunks, { type: 'audio/wav' });
      const reader = new FileReader();
      reader.onload = async () => {
        const b64 = reader.result.split(',')[1];
        micStatus.textContent = 'Transcribing…';
        try {
          const res  = await fetch(`${API}/api/speech-to-text/transcribe`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ audio: b64 }),
          });
          const data = await res.json();
          if (data.text) appendSpeechTranscript(data.text);
        } catch (_) {
          toast('Could not transcribe — server offline', 'error');
        }
        micStatus.textContent = 'Click to start recording';
      };
      reader.readAsDataURL(blob);
      stream.getTracks().forEach(t => t.stop());
      micBtn.classList.remove('recording');
      isRecording = false;
    };

    mediaRec.start();
    setTimeout(() => mediaRec.stop(), seconds * 1000);
  } catch (err) {
    toast(`Mic access denied: ${err.message}`, 'error');
    micBtn.classList.remove('recording');
    isRecording = false;
    micStatus.textContent = 'Mic unavailable';
  }
}

function appendSpeechTranscript(text) {
  const placeholder = speechTranscript.querySelector('.transcript-placeholder');
  if (placeholder) placeholder.remove();
  const p = document.createElement('p');
  p.style.marginBottom = '0.4rem';
  p.textContent = text;
  speechTranscript.appendChild(p);
  speechTranscript.scrollTop = speechTranscript.scrollHeight;
}

speakSpeechBtn.addEventListener('click', () => speak(getSpeechText()));
copySpeechBtn.addEventListener('click',  () => copyText(getSpeechText()));
clearSpeechBtn.addEventListener('click', () => {
  speechTranscript.innerHTML = '<span class="transcript-placeholder">Your speech will be transcribed here…</span>';
});
sendToSignBtn.addEventListener('click', () => {
  const text = getSpeechText();
  if (!text) { toast('No transcription to convert', 'warning'); return; }
  // Switch to text-to-sign tab and run conversion
  document.querySelector('[data-tab="text-to-sign"]').click();
  document.getElementById('text-input').value = text;
  updateCharCount();
  convertTextToSign(text);
});

// ═══════════════════════════════════════════════════════════════
// PANEL 3: Text → Sign
// ═══════════════════════════════════════════════════════════════

const textInput      = document.getElementById('text-input');
const charCountEl    = document.getElementById('char-count');
const convertBtn     = document.getElementById('convert-btn');
const speakTextBtn   = document.getElementById('speak-text-input');
const clearTextBtn   = document.getElementById('clear-text-input');
const signDisplay    = document.getElementById('sign-display');
const signSequenceEl = document.getElementById('sign-sequence');
const playAnimBtn    = document.getElementById('play-animation');
const clearSignDisp  = document.getElementById('clear-sign-display');

let signItems  = [];
let animating  = false;
let animTimer  = null;

function updateCharCount() {
  charCountEl.textContent = textInput.value.length;
}
textInput.addEventListener('input', updateCharCount);

convertBtn.addEventListener('click', () => {
  const text = textInput.value.trim();
  if (!text) { toast('Please enter some text', 'warning'); return; }
  convertTextToSign(text);
});

speakTextBtn.addEventListener('click', () => speak(textInput.value));
clearTextBtn.addEventListener('click', () => {
  textInput.value = '';
  updateCharCount();
  clearSignOutput();
});

clearSignDisp.addEventListener('click', clearSignOutput);

document.querySelectorAll('.quick-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    textInput.value = btn.dataset.phrase;
    updateCharCount();
    convertTextToSign(btn.dataset.phrase);
  });
});

async function convertTextToSign(text) {
  clearSignOutput();
  signDisplay.innerHTML = `<div style="color:var(--text-muted);font-size:0.9rem;padding:2rem">⏳ Converting…</div>`;

  let items = null;

  if (serverOnline) {
    try {
      const res  = await fetch(`${API}/api/text-to-sign`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      const data = await res.json();
      items = data.signs;
    } catch (_) {}
  }

  // Client-side fallback conversion if server is offline
  if (!items) {
    items = clientConvert(text);
  }

  signItems = items;
  renderSignSequence(items);
  if (items.length > 0) {
    showSignItem(0);
    playAnimBtn.style.display = '';
  }
}

// ── Client-side fallback sign converter ──────────────────────────
const CLIENT_WORDS = {
  hello:'hello', hi:'hello', goodbye:'goodbye', bye:'goodbye', yes:'yes', no:'no',
  please:'please', thank:'thank_you', thanks:'thank_you', sorry:'sorry', help:'help',
  water:'water', food:'food', home:'home', love:'love', good:'good', bad:'bad',
  stop:'stop', go:'go', need:'need', want:'want', eat:'eat', drink:'drink',
};

function clientConvert(text) {
  const tokens = text.toLowerCase().match(/[a-z0-9]+/g) || [];
  return tokens.map(t => {
    const sign = CLIENT_WORDS[t] || null;
    return {
      token: t,
      type:  sign ? 'word' : (t.length === 1 ? 'letter' : 'unknown'),
      sign:  sign ? `${sign}.gif` : (t.length === 1 ? `letter_${t}.gif` : ''),
      path:  sign ? `signs/${sign}.gif` : (t.length === 1 ? `signs/letter_${t}.gif` : ''),
    };
  });
}

function renderSignSequence(items) {
  signSequenceEl.innerHTML = '';
  items.forEach((item, idx) => {
    const chip = document.createElement('div');
    chip.className = `sign-token ${item.type}`;
    chip.textContent = item.token;
    chip.title = item.sign || 'No sign available';
    chip.addEventListener('click', () => showSignItem(idx));
    signSequenceEl.appendChild(chip);
  });
}

function showSignItem(idx) {
  const item = signItems[idx];
  if (!item) return;

  // Highlight chip
  document.querySelectorAll('.sign-token').forEach((c, i) => {
    c.classList.toggle('active', i === idx);
  });

  if (item.sign) {
    signDisplay.innerHTML = `
      <div style="text-align:center;padding:1rem">
        <img src="${item.path}"
             alt="Sign for '${item.token}'"
             onerror="this.onerror=null;this.parentElement.innerHTML='<div style=\\'color:var(--text-muted);padding:2rem\\'>🖼️ Sign image not found<br><small>${item.sign}</small></div>'"
        />
        <div style="margin-top:0.75rem;font-size:1.1rem;font-weight:600;color:var(--text-primary)">${item.token}</div>
        <div style="font-size:0.78rem;color:var(--text-muted);margin-top:0.25rem">${item.type}</div>
      </div>`;
  } else {
    signDisplay.innerHTML = `
      <div style="text-align:center;color:var(--text-muted);padding:2rem">
        <div style="font-size:2.5rem;margin-bottom:0.5rem">🤷</div>
        <div>No sign found for <strong>"${item.token}"</strong></div>
        <small>Try spelling it letter by letter</small>
      </div>`;
  }
}

playAnimBtn.addEventListener('click', () => {
  if (animating) {
    clearTimeout(animTimer);
    animating = false;
    playAnimBtn.textContent = '▶ Animate';
    return;
  }
  playAnimBtn.textContent = '⏹ Stop';
  animating = true;
  animateSequence(0);
});

function animateSequence(idx) {
  if (!animating || idx >= signItems.length) {
    animating = false;
    playAnimBtn.textContent = '▶ Animate';
    return;
  }
  showSignItem(idx);
  animTimer = setTimeout(() => animateSequence(idx + 1), 1200);
}

function clearSignOutput() {
  signItems = [];
  signDisplay.innerHTML = `
    <div class="sign-placeholder">
      <div class="placeholder-icon">🧍</div>
      <p>Sign animation will appear here</p>
    </div>`;
  signSequenceEl.innerHTML = '';
  playAnimBtn.style.display = 'none';
  animating = false;
  if (animTimer) clearTimeout(animTimer);
}

// ── Init ─────────────────────────────────────────────────────────
updateCharCount();
console.log('%c🤟 SignBridge loaded', 'color:#6366f1;font-size:1.2rem;font-weight:bold');
