(() => {
  "use strict";

  const EYE_CLOSED = "M2 12C5 12.5 19 12.5 22 12C19 13 5 13 2 12Z";
  const EYE_OPEN = "M2 12C5 6 19 6 22 12C19 18 5 18 2 12Z";
  const NUMBER = /-?\d+(?:\.\d+)?/g;
  const FROM = EYE_CLOSED.match(NUMBER).map(Number);
  const TO = EYE_OPEN.match(NUMBER).map(Number);
  const DURATION_MS = 380;

  // Both paths share the same commands, so every number can be blended.
  function eyePath(progress) {
    let index = 0;
    return EYE_OPEN.replace(NUMBER, () => {
      const value = FROM[index] + (TO[index] - FROM[index]) * progress;
      index += 1;
      return String(Number(value.toFixed(3)));
    });
  }

  function easeOutBack(t) {
    const c1 = 1.2;
    const c3 = c1 + 1;
    return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
  }

  const prefersReducedMotion = () =>
    typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;

  function setup(button) {
    if (button.dataset.revealReady) return;
    const input = document.getElementById(button.getAttribute("aria-controls") || "");
    const eye = button.querySelector(".eye-path");
    if (!input || !eye) return;
    button.dataset.revealReady = "1";
    const field = button.closest(".password-field");

    let progress = input.type === "text" ? 1 : 0;
    let frame = 0;
    eye.setAttribute("d", eyePath(progress));

    function animateTo(target) {
      cancelAnimationFrame(frame);
      if (prefersReducedMotion()) {
        progress = target;
        eye.setAttribute("d", eyePath(progress));
        return;
      }
      const start = progress;
      const began = performance.now();
      const step = (now) => {
        const t = Math.min(1, (now - began) / DURATION_MS);
        progress = start + (target - start) * easeOutBack(t);
        eye.setAttribute("d", eyePath(progress));
        if (t < 1) frame = requestAnimationFrame(step);
      };
      frame = requestAnimationFrame(step);
    }

    // Keep the caret in the field when the eye is clicked.
    button.addEventListener("mousedown", (event) => event.preventDefault());
    button.addEventListener("click", () => {
      const reveal = input.type === "password";
      input.type = reveal ? "text" : "password";
      const label = reveal ? "Hide password" : "Show password";
      button.setAttribute("aria-label", label);
      button.setAttribute("title", label);
      button.setAttribute("aria-pressed", String(reveal));
      if (field) field.setAttribute("data-revealed", String(reveal));
      animateTo(reveal ? 1 : 0);
      input.focus({ preventScroll: true });
    });
  }

  function init() {
    document.querySelectorAll("[data-password-reveal]").forEach(setup);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
