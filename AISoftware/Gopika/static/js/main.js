// Mobile navigation toggle
document.addEventListener("DOMContentLoaded", function () {
  const toggle = document.getElementById("navToggle");
  const nav = document.getElementById("mainNav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      nav.classList.toggle("open");
    });
  }

  // Live character counter on the assistant textarea
  const ta = document.getElementById("user_input");
  const count = document.getElementById("charCount");
  if (ta && count) {
    const update = () => (count.textContent = ta.value.length);
    ta.addEventListener("input", update);
    update();
  }
});
