// Helpdesk front end (tiny on purpose).

// Log the agent out after this long without keyboard/mouse activity, so an
// unattended screen doesn't stay signed in. The server sends its idle timeout
// in /api/me; this default only applies if it is missing.
const DEFAULT_IDLE_LOGOUT_MS = 8 * 60 * 60 * 1000;
let idleLogoutMs = DEFAULT_IDLE_LOGOUT_MS;

let idleTimer = null;

function resetIdleTimer() {
  clearTimeout(idleTimer);
  idleTimer = setTimeout(() => {
    document.cookie = "hd_session=; Max-Age=0; Path=/";
    window.location.href = "/?reason=idle";
  }, idleLogoutMs);
}

async function boot() {
  const res = await fetch("/api/me", { credentials: "same-origin" });
  const app = document.getElementById("app");
  if (res.status === 401) {
    app.textContent = "Please sign in.";
    return;
  }
  const me = await res.json();
  app.textContent = "Signed in as " + me.user;
  if (me.idle_timeout_seconds) {
    idleLogoutMs = me.idle_timeout_seconds * 1000;
  }
  ["mousemove", "keydown", "click"].forEach((ev) => document.addEventListener(ev, resetIdleTimer));
  resetIdleTimer();
}

boot();
