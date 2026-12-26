(() => {
  const sidebar = document.querySelector(".md-nav--primary");
  if (!sidebar) return;

  // Close siblings only, so a nested chapter never closes its own platform.
  sidebar.addEventListener("change", ({ target }) => {
    if (!target.matches(".md-nav__item--nested > input.md-nav__toggle")) return;
    const item = target.parentElement;
    item.querySelector(":scope > .md-nav__container > label")
      ?.setAttribute("aria-expanded", String(target.checked));
    if (!target.checked) return;
    for (const sibling of item.parentElement.querySelectorAll(
      ":scope > .md-nav__item--nested > input.md-nav__toggle:checked"
    )) {
      if (sibling !== target) {
        sibling.checked = false;
        sibling.dispatchEvent(new Event("change", { bubbles: true }));
      }
    }
  });
})();
