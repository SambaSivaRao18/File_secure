document.addEventListener('DOMContentLoaded', () => {
    checkKeyStatus();

    // Key Generation
    document.getElementById('btn-generate-key').addEventListener('click', async () => {
        try {
            const response = await fetch('/api/key/generate', { method: 'POST' });
            const data = await response.json();
            if (data.success) {
                showToast(data.message, 'success');
                checkKeyStatus();
            } else {
                showToast(data.message, 'error');
            }
        } catch (e) {
            showToast('Failed to generate key', 'error');
        }
    });

    // File Upload Handling
    setupFileUpload('drop-zone-encrypt', 'file-encrypt', 'file-info-encrypt', 'btn-encrypt', '/api/encrypt');
    setupFileUpload('drop-zone-decrypt', 'file-decrypt', 'file-info-decrypt', 'btn-decrypt', '/api/decrypt');
});

async function checkKeyStatus() {
    try {
        const response = await fetch('/api/key/status');
        const status = await response.json();

        const hasKey = status.keyring || status.env || status.file;

        const pill = document.getElementById('key-status-pill');
        const dot = pill.querySelector('.status-dot');
        const text = document.getElementById('status-text');

        if (hasKey) {
            dot.className = 'status-dot active';
            text.textContent = 'Key Active';
        } else {
            dot.className = 'status-dot inactive';
            text.textContent = 'No Key Found';
        }

        updateStatusItem('status-keyring', status.keyring);
        updateStatusItem('status-env', status.env);
        updateStatusItem('status-file', status.file);

    } catch (e) {
        console.error('Error checking key status:', e);
    }
}

function updateStatusItem(id, isActive) {
    const el = document.getElementById(id);
    if (isActive) {
        el.classList.add('active');
    } else {
        el.classList.remove('active');
    }
}

function setupFileUpload(dropZoneId, inputId, infoId, btnId, endpoint) {
    const dropZone = document.getElementById(dropZoneId);
    const input = document.getElementById(inputId);
    const info = document.getElementById(infoId);
    const btn = document.getElementById(btnId);
    let selectedFile = null;

    dropZone.addEventListener('click', () => input.click());

    input.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            handleFileSelect(e.dataTransfer.files[0]);
        }
    });

    function handleFileSelect(file) {
        selectedFile = file;
        info.textContent = `Selected: ${file.name}`;
        btn.disabled = false;
        btn.classList.add('ready');
    }

    btn.addEventListener('click', async () => {
        if (!selectedFile) return;

        const formData = new FormData();
        formData.append('file', selectedFile);

        btn.disabled = true;
        btn.textContent = 'Processing...';

        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                const blob = await response.blob();
                const downloadUrl = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = downloadUrl;

                // Get filename from header or default
                const contentDisposition = response.headers.get('Content-Disposition');
                let filename = 'downloaded_file';
                if (contentDisposition) {
                    const filenameMatch = contentDisposition.match(/filename="?([^"]+)"?/);
                    if (filenameMatch.length === 2)
                        filename = filenameMatch[1];
                }

                a.download = filename;
                document.body.appendChild(a);
                a.click();
                a.remove();

                showToast('File processed successfully!', 'success');

                // Reset UI
                selectedFile = null;
                info.textContent = '';
                btn.disabled = true;
                btn.classList.remove('ready');
                btn.textContent = endpoint.includes('encrypt') ? 'Encrypt & Download' : 'Decrypt & Download';

            } else {
                const errorData = await response.json();
                showToast(errorData.error || 'Operation failed', 'error');
                btn.disabled = false;
                btn.textContent = endpoint.includes('encrypt') ? 'Encrypt & Download' : 'Decrypt & Download';
            }
        } catch (e) {
            showToast('Network error occurred', 'error');
            btn.disabled = false;
            btn.textContent = endpoint.includes('encrypt') ? 'Encrypt & Download' : 'Decrypt & Download';
        }
    });
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    let icon = '';
    if (type === 'success') icon = '<i class="fa-solid fa-check-circle"></i>';
    else if (type === 'error') icon = '<i class="fa-solid fa-circle-exclamation"></i>';

    toast.innerHTML = `${icon} <span>${message}</span>`;

    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}
