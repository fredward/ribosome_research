/* Translation Atlas — Lightweight Interactions (zero external dependencies) */
document.addEventListener("DOMContentLoaded", () => {
  // 1. Catalog Topic Filtering + Live Search (index.html)
  const pills = document.querySelectorAll(".filter-pill");
  const searchInput = document.getElementById("catalog-search");
  const rows = document.querySelectorAll(".finding-row");
  let activeTopic = "all";

  function applyFilter() {
    const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
    rows.forEach((row) => {
      const topics = (row.dataset.topics || "").toLowerCase();
      const text = row.textContent.toLowerCase();
      const topicOk = activeTopic === "all" || topics.includes(activeTopic);
      const textOk = !q || text.includes(q);
      row.classList.toggle("hidden", !(topicOk && textOk));
    });
  }

  pills.forEach((p) => {
    p.addEventListener("click", () => {
      pills.forEach((x) => x.classList.remove("active"));
      p.classList.add("active");
      activeTopic = p.dataset.topic || "all";
      applyFilter();
    });
  });
  if (searchInput) searchInput.addEventListener("input", applyFilter);

  // 2. Significance toggle
  const sigToggle = document.querySelector(".sig-toggle");
  const sigBox = document.querySelector(".significance-box");
  if (sigToggle && sigBox) {
    sigToggle.addEventListener("click", () => {
      const collapsed = sigBox.classList.toggle("collapsed");
      sigToggle.textContent = collapsed ? "+" : "×";
      sigToggle.setAttribute("aria-expanded", String(!collapsed));
    });
  }

  // 3. Open all / Close all evidence accordions
  const allBtn = document.querySelector(".accordion-all-btn");
  if (allBtn) {
    const items = Array.from(document.querySelectorAll("details.evidence-item"));
    function syncLabel() {
      const allOpen = items.every((d) => d.open);
      allBtn.textContent = allOpen ? "CLOSE ALL" : "OPEN ALL";
    }
    allBtn.addEventListener("click", () => {
      const allOpen = items.every((d) => d.open);
      items.forEach((d) => { d.open = !allOpen; });
      syncLabel();
    });
    items.forEach((d) => d.addEventListener("toggle", syncLabel));
    syncLabel();
  }

  // 4. Figure lightbox modal
  const imgModal = document.getElementById("fig-modal");
  const modalImg = document.getElementById("fig-modal-img");
  function openLightbox(src, alt) {
    if (!imgModal || !modalImg) return;
    modalImg.src = src;
    modalImg.alt = alt || "";
    imgModal.classList.add("open");
  }
  document.querySelectorAll(".figure-frame img, .zoom-btn").forEach((el) => {
    el.addEventListener("click", () => {
      const frame = el.closest(".figure-frame");
      const img = frame ? frame.querySelector("img") : null;
      if (img) openLightbox(img.src, img.alt);
    });
  });

  // 5. Thread preview modal
  const threadBtn = document.getElementById("open-thread-btn");
  const threadModal = document.getElementById("thread-modal");
  if (threadBtn && threadModal) {
    threadBtn.addEventListener("click", () => threadModal.classList.add("open"));
  }

  // Close any modal on backdrop click or close button or Escape
  document.querySelectorAll(".modal-backdrop").forEach((bd) => {
    bd.addEventListener("click", (e) => {
      if (e.target === bd || e.target.classList.contains("modal-close")) {
        bd.classList.remove("open");
      }
    });
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      document.querySelectorAll(".modal-backdrop.open").forEach((m) => m.classList.remove("open"));
    }
  });

  // 6. Copy citation button
  const toast = document.getElementById("toast");
  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add("show");
    setTimeout(() => toast.classList.remove("show"), 2200);
  }
  const citeBtn = document.getElementById("copy-cite-btn");
  if (citeBtn) {
    citeBtn.addEventListener("click", async () => {
      const citeText = citeBtn.dataset.cite || document.title;
      try {
        await navigator.clipboard.writeText(citeText);
        showToast("CITATION COPIED");
      } catch {
        showToast("PRESS CTRL+C TO COPY");
      }
    });
  }
  const copyThreadBtn = document.getElementById("copy-thread-btn");
  if (copyThreadBtn) {
    copyThreadBtn.addEventListener("click", async () => {
      const posts = Array.from(document.querySelectorAll(".thread-post-body"))
        .map((el, i) => `${i + 1}/ ${el.textContent.trim()}`)
        .join("\n\n");
      try {
        await navigator.clipboard.writeText(posts);
        showToast("ALL THREAD POSTS COPIED");
      } catch {
        showToast("COPY FAILED");
      }
    });
  }

  // 7. Left-rail active section scroll spy
  const tocLinks = Array.from(document.querySelectorAll(".toc-list a[href^='#']"));
  if (tocLinks.length) {
    const sections = tocLinks
      .map((a) => document.querySelector(a.getAttribute("href")))
      .filter(Boolean);
    const obs = new IntersectionObserver(
      (entries) => {
        entries.forEach((en) => {
          if (en.isIntersecting) {
            tocLinks.forEach((a) => a.classList.remove("active"));
            const match = tocLinks.find((a) => a.getAttribute("href") === `#${en.target.id}`);
            if (match) match.classList.add("active");
          }
        });
      },
      { rootMargin: "-20% 0px -65% 0px" }
    );
    sections.forEach((s) => obs.observe(s));
  }
});
