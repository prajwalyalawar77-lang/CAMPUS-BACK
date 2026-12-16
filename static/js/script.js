/* ============================================================
   CAMPUS BACK — front-end interactions
   ============================================================ */
(function () {
  "use strict";

  // ---- Auto-dismiss flash messages -------------------------
  document.querySelectorAll(".flash-stack .alert").forEach(function (alertEl) {
    setTimeout(function () {
      if (window.bootstrap && bootstrap.Alert) {
        bootstrap.Alert.getOrCreateInstance(alertEl).close();
      }
    }, 6000);
  });

  // ---- Highlight the current nav link -----------------------
  var path = window.location.pathname;
  document.querySelectorAll(".navbar .nav-link").forEach(function (link) {
    var href = link.getAttribute("href");
    if (!href || href === "/") return;
    if (path === href || path.indexOf(href + "/") === 0) {
      link.classList.add("active");
      link.style.color = "var(--blue)";
      link.style.background = "var(--blue-soft)";
    }
  });

  // ---- Show / hide password --------------------------------
  document.querySelectorAll(".toggle-pass").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = btn.parentElement.querySelector("input");
      if (!input) return;
      var showing = input.type === "text";
      input.type = showing ? "password" : "text";
      btn.innerHTML = showing
        ? '<i class="bi bi-eye"></i>'
        : '<i class="bi bi-eye-slash"></i>';
      btn.setAttribute("aria-label", showing ? "Show password" : "Hide password");
    });
  });

  // ---- Image upload preview --------------------------------
  var fileInput = document.getElementById("image");
  var preview = document.getElementById("uploadPreview");
  if (fileInput && preview) {
    fileInput.addEventListener("change", function () {
      var file = fileInput.files && fileInput.files[0];
      if (!file) return;
      if (!file.type.startsWith("image/")) {
        alert("Please choose an image file.");
        fileInput.value = "";
        return;
      }
      if (file.size > 5 * 1024 * 1024) {
        alert("That image is larger than 5 MB. Please choose a smaller file.");
        fileInput.value = "";
        return;
      }
      var reader = new FileReader();
      reader.onload = function (e) {
        preview.classList.add("has-image");
        preview.innerHTML = '<img src="' + e.target.result + '" alt="Selected image preview">';
      };
      reader.readAsDataURL(file);
    });
  }

  // ---- Delete-report modal (My Reports page) ---------------
  var deleteModal = document.getElementById("deleteReportModal");
  if (deleteModal) {
    deleteModal.addEventListener("show.bs.modal", function (event) {
      var button = event.relatedTarget;
      if (!button) return;
      var name = button.getAttribute("data-name") || "this item";
      var action = button.getAttribute("data-url");
      var nameEl = document.getElementById("deleteReportName");
      var formEl = document.getElementById("deleteReportForm");
      if (nameEl) nameEl.textContent = name;
      if (formEl && action) formEl.setAttribute("action", action);
    });
  }

  // ---- Bootstrap-style form validation ---------------------
  document.querySelectorAll("form.needs-validation").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
      }
      form.classList.add("was-validated");

      var password = form.querySelector("#password");
      var confirm = form.querySelector("#confirm_password");
      if (password && confirm && password.value !== confirm.value) {
        confirm.setCustomValidity("Passwords do not match");
      } else if (confirm) {
        confirm.setCustomValidity("");
      }
    }, false);

    var confirmField = form.querySelector("#confirm_password");
    if (confirmField) {
      confirmField.addEventListener("input", function () {
        var password = form.querySelector("#password");
        if (password && confirmField.value && confirmField.value !== password.value) {
          confirmField.setCustomValidity("Passwords do not match");
        } else {
          confirmField.setCustomValidity("");
        }
      });
    }
  });

  // ---- Animated counters -----------------------------------
  var counters = document.querySelectorAll(".stat-number[data-count]");
  if (counters.length) {
    var prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var animate = function (el) {
      var target = parseInt(el.getAttribute("data-count"), 10) || 0;
      if (prefersReduced || target === 0) {
        el.textContent = target;
        return;
      }
      var duration = 900;
      var start = performance.now();
      var step = function (now) {
        var progress = Math.min((now - start) / duration, 1);
        var eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = Math.round(target * eased);
        if (progress < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };

    if ("IntersectionObserver" in window) {
      var observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            animate(entry.target);
            observer.unobserve(entry.target);
          }
        });
      }, { threshold: 0.4 });
      counters.forEach(function (c) { observer.observe(c); });
    } else {
      counters.forEach(animate);
    }
  }
})();
