/* ========================================================
   New Leaf — Gallery Page
   Category filter + Lightbox
   ======================================================== */
(function () {
    "use strict";

    document.addEventListener("DOMContentLoaded", function () {
        const grid = document.getElementById("galleryGrid");
        if (!grid) return;

        const items      = Array.from(grid.querySelectorAll(".gallery-item"));
        const filterBtns = document.querySelectorAll(".gallery-filter-btn");

        // ─── FILTER ───
        function applyFilter(slug) {
            items.forEach(function (item) {
                const cat   = item.dataset.category || "";
                const match = (slug === "all") || (cat === slug);
                item.classList.toggle("is-hidden", !match);
            });
            if (slug === "all") {
                history.replaceState(null, "", window.location.pathname);
            } else {
                history.replaceState(null, "", "#" + slug);
            }
        }

        filterBtns.forEach(function (btn) {
            btn.addEventListener("click", function () {
                filterBtns.forEach(function (b) { b.classList.remove("active"); });
                btn.classList.add("active");
                applyFilter(btn.dataset.filter || "all");
            });
        });

        // Init from URL hash
        const initialHash = window.location.hash.replace("#", "");
        if (initialHash && initialHash !== "all") {
            const matchingBtn = document.querySelector(
                '.gallery-filter-btn[data-filter="' + initialHash + '"]'
            );
            if (matchingBtn) {
                filterBtns.forEach(function (b) { b.classList.remove("active"); });
                matchingBtn.classList.add("active");
                applyFilter(initialHash);
            } else {
                applyFilter("all");
            }
        } else {
            applyFilter("all");
        }

        // ─── LIGHTBOX ───
        const lightboxEl = document.getElementById("galleryLightbox");
        if (!lightboxEl || typeof bootstrap === "undefined") return;

        const lightbox = new bootstrap.Modal(lightboxEl);

        const lbImage    = document.getElementById("lbImage");
        const lbTitle    = document.getElementById("galleryLightboxLabel");
        const lbCaption  = document.getElementById("lbCaption");
        const lbCategory = document.getElementById("lbCategory");
        const lbCounter  = document.getElementById("lbCounter");
        const lbPrev     = document.getElementById("lbPrev");
        const lbNext     = document.getElementById("lbNext");

        let lbList  = [];
        let lbIndex = 0;

        function buildList() {
            lbList = items.filter(function (it) {
                return !it.classList.contains("is-hidden");
            });
        }

        function showImage(index) {
            if (index < 0 || index >= lbList.length) return;
            lbIndex = index;
            const item = lbList[index];
            const link = item.querySelector(".gallery-link");

            lbImage.src           = link.getAttribute("href");
            lbImage.alt           = link.dataset.title || "";
            lbTitle.textContent   = link.dataset.title || "";
            lbCaption.textContent = link.dataset.caption || "";
            lbCategory.textContent = link.dataset.categoryName || "";
            lbCounter.textContent = (index + 1) + " / " + lbList.length;

            lbPrev.disabled = (index === 0);
            lbNext.disabled = (index === lbList.length - 1);
        }

        grid.addEventListener("click", function (e) {
            const link = e.target.closest(".gallery-link");
            if (!link) return;
            e.preventDefault();

            buildList();
            const item = link.closest(".gallery-item");
            const idx  = lbList.indexOf(item);
            showImage(idx >= 0 ? idx : 0);
            lightbox.show();
        });

        lbPrev.addEventListener("click", function () { showImage(lbIndex - 1); });
        lbNext.addEventListener("click", function () { showImage(lbIndex + 1); });

        // Keyboard navigation
        lightboxEl.addEventListener("keydown", function (e) {
            if (e.key === "ArrowLeft")  showImage(lbIndex - 1);
            if (e.key === "ArrowRight") showImage(lbIndex + 1);
        });

        // Reset lightbox state when closed
        lightboxEl.addEventListener("hidden.bs.modal", function () {
            lbImage.src = "";
        });
    });
})();