(function () {
  var list = document.getElementById("prank-list");
  if (list) {
    var items = Array.from(list.children);
    document.querySelectorAll(".sort-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var dir =
          btn.classList.contains("active") && btn.dataset.dir === "desc"
            ? "asc"
            : "desc";
        document.querySelectorAll(".sort-btn").forEach(function (b) {
          b.classList.remove("active");
          delete b.dataset.dir;
        });
        btn.classList.add("active");
        btn.dataset.dir = dir;
        var key = btn.dataset.sort;
        var sign = dir === "desc" ? 1 : -1;
        items
          .slice()
          .sort(function (a, b) {
            return sign * (Number(b.dataset[key]) - Number(a.dataset[key]));
          })
          .forEach(function (item) {
            list.appendChild(item);
          });
      });
    });
  }

  var CLIPBOARD_CHECK_ICON =
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" ' +
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>' +
    '<rect x="8" y="2" width="8" height="4" rx="1"/>' +
    '<polyline points="9 14 11 16 15 12"/></svg>';

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      var ok = document.execCommand("copy");
      document.body.removeChild(ta);
      ok ? resolve() : reject(new Error("copy failed"));
    });
  }

  document.querySelectorAll(".copy-btn").forEach(function (btn) {
    var icon = btn.innerHTML;
    btn.addEventListener("click", function () {
      var url = window.location.origin + "/pranks/" + btn.dataset.id + "/";
      copyText("curl -sL " + url + " | sh").then(function () {
        btn.classList.add("copied");
        btn.innerHTML = CLIPBOARD_CHECK_ICON;
        setTimeout(function () {
          btn.classList.remove("copied");
          btn.innerHTML = icon;
        }, 1200);
      });
    });
  });
})();
