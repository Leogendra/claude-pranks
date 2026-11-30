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

  var idsData = document.getElementById("prank-ids");
  if (idsData) {
    var ids = JSON.parse(idsData.textContent);
    var pick = ids[Math.floor(Math.random() * ids.length)];
    var target = "/pranks/" + pick + "/";
    var fallback = document.getElementById("fallback");
    if (fallback) fallback.href = target;
    window.location.replace(target);
  }
})();
