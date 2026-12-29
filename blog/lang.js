// Italiano / English per gli articoli del blog: due <article> (#it e #en) nella stessa pagina.
// I pulsanti [data-lang] cambiano lingua; ?lang=en nel link apre direttamente l'inglese.
(function () {
  var it = document.getElementById("it"), en = document.getElementById("en");
  if (!it || !en) return;
  var base = document.title;
  function show(l, user) {
    var e = l === "en";
    it.hidden = e; en.hidden = !e;
    document.documentElement.lang = e ? "en" : "it";
    document.title = e ? base + " (English)" : base;
    var cl = document.querySelector(".close, .xclose");
    if (cl) cl.setAttribute("aria-label", e ? "Back to the blog" : "Torna al blog");
    if (user) {
      try { var u = new URL(location.href); if (e) u.searchParams.set("lang", "en"); else u.searchParams.delete("lang"); u.hash = ""; history.replaceState(null, "", u); } catch (x) {}
      window.scrollTo(0, 0);
    }
    document.dispatchEvent(new CustomEvent("jn-lang", { detail: l }));
  }
  var q = null;
  try { q = new URLSearchParams(location.search).get("lang"); } catch (x) {}
  if (q === "en") show("en", false);
  var b = document.querySelectorAll("[data-lang]");
  for (var i = 0; i < b.length; i++) b[i].addEventListener("click", function () { show(this.getAttribute("data-lang"), true); });
})();
