document.addEventListener('DOMContentLoaded', () => {

  // ── Upload Preview ──
  const xrayInput   = document.getElementById('xray-input');
  const dropZone    = document.getElementById('drop-zone');
  const placeholder = document.getElementById('upload-placeholder');
  const previewEl   = document.getElementById('upload-preview');
  const previewImg  = document.getElementById('preview-img');
  const previewName = document.getElementById('preview-name');
  const removeBtn   = document.getElementById('remove-btn');

  function showPreview(file) {
    if (!file || !file.type.startsWith('image/')) return;
    const reader = new FileReader();
    reader.onload = e => {
      previewImg.src = e.target.result;
      previewName.textContent = file.name;
      if (placeholder) placeholder.style.display = 'none';
      if (previewEl)   previewEl.style.display = 'block';
    };
    reader.readAsDataURL(file);
  }

  function clearPreview() {
    if (xrayInput) xrayInput.value = '';
    if (previewImg) previewImg.src = '';
    if (previewName) previewName.textContent = '';
    if (placeholder) placeholder.style.display = '';
    if (previewEl)   previewEl.style.display = 'none';
  }

  if (xrayInput) {
    xrayInput.addEventListener('change', () => {
      if (xrayInput.files[0]) showPreview(xrayInput.files[0]);
    });
  }
  if (removeBtn) removeBtn.addEventListener('click', clearPreview);

  // ── Drag and Drop ──
  if (dropZone) {
    ['dragenter','dragover'].forEach(evt => {
      dropZone.addEventListener(evt, e => {
        e.preventDefault(); e.stopPropagation();
        dropZone.classList.add('drag-over');
      });
    });
    ['dragleave','dragend'].forEach(evt => {
      dropZone.addEventListener(evt, () => dropZone.classList.remove('drag-over'));
    });
    dropZone.addEventListener('drop', e => {
      e.preventDefault(); e.stopPropagation();
      dropZone.classList.remove('drag-over');
      const file = e.dataTransfer.files[0];
      if (file && xrayInput) {
        const dt = new DataTransfer();
        dt.items.add(file);
        xrayInput.files = dt.files;
        showPreview(file);
      }
    });
  }

  // ── Character Counter ──
  const textarea  = document.getElementById('symptom-input');
  const charCount = document.getElementById('char-count');
  if (textarea && charCount) {
    const update = () => {
      const n = textarea.value.length;
      charCount.textContent = n;
      charCount.style.color = n > 500 ? '#e53935' : n > 300 ? '#f59e0b' : '#94a3b8';
    };
    textarea.addEventListener('input', update);
    update();
  }

  // ── Quick Symptom Tags ──
  document.querySelectorAll('.tag[data-symptom]').forEach(btn => {
    btn.addEventListener('click', () => {
      if (!textarea) return;
      const add = btn.dataset.symptom;
      textarea.value = textarea.value
        ? textarea.value + ', ' + add
        : add;
      textarea.dispatchEvent(new Event('input'));
      textarea.focus();
    });
  });

  // ── Form Loading State ──
  document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', () => {
      const btn = form.querySelector('button[type="submit"]');
      if (btn && !btn.disabled) {
        btn.disabled = true;
        btn.innerHTML = '<span style="display:inline-block;animation:spin 1s linear infinite">⏳</span> Analyzing...';
      }
    });
  });

});
