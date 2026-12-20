/* NehaHeena — site behaviour (no libraries needed) */

/* ====== EDIT YOUR CONTACT NUMBER HERE (country code + number, digits only) ====== */
const WHATSAPP_NUMBER = "919000000000";

document.addEventListener("DOMContentLoaded", () => {
  /* ---- Mobile navigation ---- */
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.querySelector(".main-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      toggle.classList.toggle("open", open);
      toggle.setAttribute("aria-expanded", open);
    });
    nav.querySelectorAll("a").forEach(a =>
      a.addEventListener("click", () => {
        nav.classList.remove("open");
        toggle.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      })
    );
  }

  /* ---- Footer year ---- */
  document.querySelectorAll("[data-year]").forEach(el => (el.textContent = new Date().getFullYear()));

  /* ---- Scroll reveal ---- */
  const revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) { e.target.classList.add("visible"); io.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    revealEls.forEach(el => io.observe(el));
  } else {
    revealEls.forEach(el => el.classList.add("visible"));
  }

  /* ---- Gallery filters ---- */
  const filterBtns = document.querySelectorAll(".filter-btn");
  const items = document.querySelectorAll(".gallery-item");
  filterBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      filterBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      const f = btn.dataset.filter;
      items.forEach(it => it.classList.toggle("hide", f !== "all" && it.dataset.category !== f));
    });
  });

  /* ---- Lightbox ---- */
  const lb = document.querySelector(".lightbox");
  if (lb && items.length) {
    const lbImg = lb.querySelector("img");
    const lbCap = lb.querySelector("figcaption");
    let current = 0;
    const visible = () => [...items].filter(i => !i.classList.contains("hide"));
    const show = idx => {
      const list = visible();
      current = (idx + list.length) % list.length;
      const img = list[current].querySelector("img");
      lbImg.src = img.src;
      lbImg.alt = img.alt;
      lbCap.textContent = list[current].querySelector("figcaption")?.textContent || img.alt;
    };
    items.forEach(it => it.addEventListener("click", () => {
      show(visible().indexOf(it));
      lb.classList.add("open");
      document.body.style.overflow = "hidden";
    }));
    const close = () => { lb.classList.remove("open"); document.body.style.overflow = ""; };
    lb.querySelector(".lb-close").addEventListener("click", close);
    lb.querySelector(".lb-prev").addEventListener("click", e => { e.stopPropagation(); show(current - 1); });
    lb.querySelector(".lb-next").addEventListener("click", e => { e.stopPropagation(); show(current + 1); });
    lb.addEventListener("click", e => { if (e.target === lb) close(); });
    document.addEventListener("keydown", e => {
      if (!lb.classList.contains("open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(current - 1);
      if (e.key === "ArrowRight") show(current + 1);
    });
  }

  /* ---- Booking enquiry form -> opens WhatsApp with the details filled in ---- */
  const form = document.querySelector("#enquiry-form");
  if (form) {
    form.addEventListener("submit", e => {
      e.preventDefault();
      const d = new FormData(form);
      const msg =
        `Hello NehaHeena! I'd like to enquire about mehndi.\n\n` +
        `Name: ${d.get("name")}\n` +
        `Phone: ${d.get("phone")}\n` +
        `Service: ${d.get("service")}\n` +
        `Event date: ${d.get("date") || "-"}\n` +
        `Location: ${d.get("location") || "-"}\n` +
        `Number of guests for mehndi: ${d.get("guests") || "-"}\n` +
        `Message: ${d.get("message") || "-"}`;
      window.open(`https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(msg)}`, "_blank");
    });
  }

  /* ---- All WhatsApp links use the number above ---- */
  document.querySelectorAll("[data-wa]").forEach(a => {
    const text = a.dataset.wa || "Hello NehaHeena! I'd like to enquire about mehndi.";
    a.href = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(text)}`;
    a.target = "_blank";
    a.rel = "noopener";
  });
});
