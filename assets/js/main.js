/* 北京博雅明悦学校 · 站点交互（原生 JS，无依赖） */
(function () {
  "use strict";

  // 1. 移动端导航折叠
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.tagName === "A") nav.classList.remove("open");
    });
  }

  // 2. 当前页导航高亮（用 body[data-page] 对 data-nav 属性）
  var page = document.body.getAttribute("data-page");
  if (page) {
    var links = document.querySelectorAll("#site-nav a[data-nav]");
    for (var i = 0; i < links.length; i++) {
      if (links[i].getAttribute("data-nav") === page) links[i].classList.add("active");
    }
  }

  // 3. 相册灯箱
  var items = Array.prototype.slice.call(document.querySelectorAll("[data-lightbox]"));
  if (!items.length) return;

  var box = document.createElement("div");
  box.className = "lightbox";
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.innerHTML =
    '<button class="prev" aria-label="上一张">&#8249;</button>' +
    '<img alt="">' +
    '<button class="next" aria-label="下一张">&#8250;</button>' +
    '<button class="close" aria-label="关闭">&#10005;</button>' +
    '<div class="cap"></div>';
  document.body.appendChild(box);

  var imgEl = box.querySelector("img");
  var capEl = box.querySelector(".cap");
  var idx = 0;

  function show(i) {
    idx = (i + items.length) % items.length;
    var el = items[idx];
    imgEl.src = el.getAttribute("data-lightbox") || el.querySelector("img").src;
    imgEl.alt = el.getAttribute("data-caption") || "";
    capEl.textContent = (el.getAttribute("data-caption") || "") + "  (" + (idx + 1) + " / " + items.length + ")";
  }
  function open(i) { show(i); box.classList.add("open"); document.body.style.overflow = "hidden"; }
  function close() { box.classList.remove("open"); document.body.style.overflow = ""; }

  items.forEach(function (el, i) {
    if (el.tagName !== "A") el.tabIndex = 0;
    el.addEventListener("click", function (e) { e.preventDefault(); open(i); });
    el.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(i); }
    });
  });
  box.querySelector(".prev").addEventListener("click", function (e) { e.stopPropagation(); show(idx - 1); });
  box.querySelector(".next").addEventListener("click", function (e) { e.stopPropagation(); show(idx + 1); });
  box.querySelector(".close").addEventListener("click", close);
  box.addEventListener("click", function (e) { if (e.target === box) close(); });
  document.addEventListener("keydown", function (e) {
    if (!box.classList.contains("open")) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowLeft") show(idx - 1);
    if (e.key === "ArrowRight") show(idx + 1);
  });
})();
