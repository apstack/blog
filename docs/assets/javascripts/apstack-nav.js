(function () {
  function initApstackHeader() {
    var nav = document.getElementById("site-navigation");
    var toggle = document.getElementById("ap-nav-toggle");
    var dropdowns = Array.prototype.slice.call(document.querySelectorAll(".nav-dropdown"));

    if (!nav || !toggle || toggle.dataset.bound === "true") {
      return;
    }
    toggle.dataset.bound = "true";

    var iconMenu = toggle.querySelector(".icon-menu");
    var iconClose = toggle.querySelector(".icon-close");

    function closeDropdowns(except) {
      dropdowns.forEach(function (dd) {
        if (dd === except) return;
        dd.setAttribute("data-open", "false");
        var btn = dd.querySelector(".nav-dropdown-trigger");
        var menu = dd.querySelector(".nav-dropdown-menu");
        if (btn) btn.setAttribute("aria-expanded", "false");
        if (menu) menu.hidden = true;
      });
    }

    function setMobileOpen(open) {
      nav.setAttribute("data-open", open ? "true" : "false");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      if (iconMenu) iconMenu.hidden = open;
      if (iconClose) iconClose.hidden = !open;
      if (!open) closeDropdowns(null);
    }

    toggle.addEventListener("click", function () {
      var isOpen = nav.getAttribute("data-open") === "true";
      setMobileOpen(!isOpen);
    });

    dropdowns.forEach(function (dd) {
      var btn = dd.querySelector(".nav-dropdown-trigger");
      var menu = dd.querySelector(".nav-dropdown-menu");
      if (!btn || !menu) return;

      btn.addEventListener("click", function (e) {
        e.stopPropagation();
        var isOpen = dd.getAttribute("data-open") === "true";
        closeDropdowns(dd);
        var next = !isOpen;
        dd.setAttribute("data-open", next ? "true" : "false");
        btn.setAttribute("aria-expanded", next ? "true" : "false");
        menu.hidden = !next;
      });

      dd.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && dd.getAttribute("data-open") === "true") {
          e.stopPropagation();
          closeDropdowns(null);
          btn.focus();
        }
      });

      menu.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", function () {
          setMobileOpen(false);
        });
      });
    });

    nav.querySelectorAll(":scope > a").forEach(function (link) {
      link.addEventListener("click", function () {
        setMobileOpen(false);
      });
    });

    document.addEventListener("mousedown", function (e) {
      var clickedInsideDropdown = dropdowns.some(function (dd) {
        return dd.contains(e.target);
      });
      if (!clickedInsideDropdown) {
        closeDropdowns(null);
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        if (nav.getAttribute("data-open") === "true") {
          setMobileOpen(false);
          toggle.focus();
        } else {
          closeDropdowns(null);
        }
      }
    });
  }

  if (typeof document$ !== "undefined") {
    document$.subscribe(initApstackHeader);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initApstackHeader);
  } else {
    initApstackHeader();
  }
})();
