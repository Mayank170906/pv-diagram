document.addEventListener("DOMContentLoaded", () => {
  // Add copy buttons to every code block
  document.querySelectorAll("pre").forEach((pre) => {
    const btn = document.createElement("button");
    btn.className = "copy-btn";
    btn.type = "button";
    btn.textContent = "Copy";
    btn.addEventListener("click", async () => {
      const code = pre.querySelector("code");
      const text = code ? code.textContent : pre.textContent;
      try {
        await navigator.clipboard.writeText(text);
        btn.textContent = "Copied!";
        btn.classList.add("copied");
        setTimeout(() => {
          btn.textContent = "Copy";
          btn.classList.remove("copied");
        }, 1600);
      } catch {
        btn.textContent = "Select & Ctrl+C";
      }
    });
    pre.appendChild(btn);
  });

  // Live section search
  const searchInput = document.getElementById("doc-search");
  const sections = Array.from(document.querySelectorAll("main section[id]"));
  const navLinks = Array.from(document.querySelectorAll(".sidebar .nav-link"));

  if (searchInput) {
    searchInput.addEventListener("input", () => {
      const q = searchInput.value.trim().toLowerCase();
      sections.forEach((sec) => {
        const match = !q || sec.textContent.toLowerCase().includes(q);
        sec.classList.toggle("hidden-by-search", !match);
      });
      navLinks.forEach((link) => {
        const href = link.getAttribute("href") || "";
        if (!href.startsWith("#")) return;
        const target = document.getElementById(href.slice(1));
        if (target) {
          link.style.display = target.classList.contains("hidden-by-search") ? "none" : "flex";
        }
      });
    });
  }

  // Highlight active nav link on scroll
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          const id = entry.target.getAttribute("id");
          navLinks.forEach((link) => {
            link.classList.toggle("active", link.getAttribute("href") === `#${id}`);
          });
        }
      });
    },
    { rootMargin: "-15% 0px -70% 0px" }
  );

  sections.forEach((sec) => observer.observe(sec));

  // Mobile sidebar toggle
  const toggleBtn = document.getElementById("mobile-toggle");
  const sidebar = document.querySelector(".sidebar");
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
    navLinks.forEach((link) => {
      link.addEventListener("click", () => sidebar.classList.remove("open"));
    });
  }
});
