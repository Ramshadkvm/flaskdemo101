// Progressive enhancement: live client-side filtering while keeping server-side search intact.
document.addEventListener("DOMContentLoaded", () => {
  const searchInput = document.getElementById("task-search");
  const taskList = document.getElementById("task-list");

  if (!searchInput || !taskList) {
    return;
  }

  const items = Array.from(taskList.querySelectorAll(".task-item"));

  searchInput.addEventListener("input", () => {
    const query = searchInput.value.trim().toLowerCase();
    for (const item of items) {
      const title = item.dataset.title || "";
      const category = item.dataset.category || "";
      const matches = !query || title.includes(query) || category.includes(query);
      item.classList.toggle("is-hidden", !matches);
    }
  });
});
