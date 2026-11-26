// Helpdesk front end (tiny on purpose).

// Log the agent out after this long without keyboard/mouse activity, so an
// unattended screen doesn't stay signed in. Mirrors the server idle timeout.
const IDLE_LOGOUT_MS = 30 * 60 * 1000;

let idleTimer = null;

function resetIdleTimer() {
  clearTimeout(idleTimer);
  idleTimer = setTimeout(() => {
    document.cookie = "hd_session=; Max-Age=0; Path=/";
    window.location.href = "/?reason=idle";
  }, IDLE_LOGOUT_MS);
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
  ["mousemove", "keydown", "click"].forEach((ev) => document.addEventListener(ev, resetIdleTimer));
  resetIdleTimer();
}

boot();
