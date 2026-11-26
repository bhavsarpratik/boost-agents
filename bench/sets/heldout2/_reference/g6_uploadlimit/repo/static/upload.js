// Client-side checks for the upload page. The server enforces the real limit;
// this just saves people from waiting for a big upload to be rejected.
// Keep in sync with config/app.ini [uploads] max_upload_mb.
const MAX_UPLOAD_MB = 50;
const MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024;

function showError(msg) {
  const el = document.getElementById("upload-error");
  el.textContent = msg;
  el.hidden = false;
}

async function upload(file) {
  if (file.size > MAX_UPLOAD_BYTES) {
    showError(`${file.name} is too large. Files must be ${MAX_UPLOAD_MB} MB or smaller.`);
    return;
  }
  const res = await fetch("/api/upload", {
    method: "POST",
    headers: { "X-Filename": file.name },
    body: file,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    showError(body.error || `Upload failed (${res.status}).`);
    return;
  }
  document.getElementById("upload-ok").hidden = false;
}

document.getElementById("file").addEventListener("change", (e) => {
  for (const f of e.target.files) upload(f);
});
