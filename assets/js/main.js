/* 北京博雅明悦学校 · 站点交互 + 多语言（原生 JS，无依赖） */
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

  // 2. 当前页导航高亮
  var page = document.body.getAttribute("data-page");
  if (page) {
    var links = document.querySelectorAll("#site-nav a[data-nav]");
    for (var i = 0; i < links.length; i++) {
      if (links[i].getAttribute("data-nav") === page) links[i].classList.add("active");
    }
  }

  // 3. 相册灯箱
  var items = Array.prototype.slice.call(document.querySelectorAll("[data-lightbox]"));
  var box = null, imgEl = null, capEl = null, idx = 0;
  if (items.length) {
    box = document.createElement("div");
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
    imgEl = box.querySelector("img");
    capEl = box.querySelector(".cap");

    var show = function (i) {
      idx = (i + items.length) % items.length;
      var el = items[idx];
      imgEl.src = el.getAttribute("data-lightbox") || el.querySelector("img").src;
      imgEl.alt = el.getAttribute("data-caption") || "";
      capEl.textContent = (el.getAttribute("data-caption") || "") + "  (" + (idx + 1) + " / " + items.length + ")";
    };
    var close = function () { box.classList.remove("open"); document.body.style.overflow = ""; };
    var open = function (i) { show(i); box.classList.add("open"); document.body.style.overflow = "hidden"; };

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
  }

  // 4. 多语言切换（中文 / English / Español / 日本語 / עברית）
  var KEYS = window.I18N_KEYS || [];
  if (!KEYS.length) return;
  var INDEX = Object.create(null);
  for (var k = 0; k < KEYS.length; k++) INDEX[KEYS[k]] = k;
  var SUPPORTED = ["zh", "zh-TW", "en", "es", "ja", "he", "pt", "mn", "ko", "ar", "hi"];
  var STORE = "boya-lang";
  var ATTRS = ["alt", "aria-label", "title", "data-caption"];

  // 导航栏各语言的精简频道标签（只影响顶部导航，不改变页面大标题）
  var NAV_LABELS = {
    zh: { home: "首页", about: "学校简介", courses: "课程中心", teachers: "师资团队", gallery: "学校相册", news: "新闻中心", qa: "招生问答" },
    "zh-TW": { home: "首頁", about: "學校簡介", courses: "課程中心", teachers: "師資團隊", gallery: "學校相冊", news: "新聞中心", qa: "招生問答" },
    en: { home: "Home", about: "About", courses: "Curriculum", teachers: "Faculty", gallery: "Gallery", news: "News", qa: "Admissions" },
    es: { home: "Inicio", about: "Nosotros", courses: "Cursos", teachers: "Profesorado", gallery: "Galería", news: "Noticias", qa: "Admisiones" },
    ja: { home: "ホーム", about: "学校概要", courses: "カリキュラム", teachers: "教員紹介", gallery: "ギャラリー", news: "ニュース", qa: "入試Q&A" },
    he: { home: "בית", about: "אודות", courses: "תוכנית", teachers: "סגל", gallery: "גלריה", news: "חדשות", qa: "שאלות" },
    pt: { home: "Início", about: "Sobre", courses: "Cursos", teachers: "Docentes", gallery: "Galeria", news: "Notícias", qa: "Admissões" },
    mn: { home: "Нүүр", about: "Сургууль", courses: "Хичээл", teachers: "Багш нар", gallery: "Зураг", news: "Мэдээ", qa: "Элсэлт" },
    ko: { home: "홈", about: "학교 소개", courses: "과정", teachers: "교사진", gallery: "앨범", news: "뉴스", qa: "Q&A" },
    ar: { home: "الرئيسية", about: "عن المدرسة", courses: "البرامج", teachers: "المعلمون", gallery: "الألبوم", news: "الأخبار", qa: "الأسئلة" },
    hi: { home: "मुखपृष्ठ", about: "परिचय", courses: "पाठ्यक्रम", teachers: "शिक्षक", gallery: "गैलरी", news: "समाचार", qa: "प्रश्न" }
  };

  function norm(s) { return String(s).replace(/\s+/g, " ").trim(); }

  var textNodes = null, attrEls = null;

  function collect() {
    textNodes = [];
    var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode;
        if (!p) return NodeFilter.FILTER_REJECT;
        var tag = p.nodeName;
        if (tag === "SCRIPT" || tag === "STYLE" || tag === "NOSCRIPT" || tag === "OPTION" || p.id === "lang-select") {
          return NodeFilter.FILTER_REJECT;
        }
        return NodeFilter.FILTER_ACCEPT;
      }
    }, false);
    var n;
    while ((n = walker.nextNode())) textNodes.push(n);

    attrEls = Array.prototype.slice.call(document.querySelectorAll("[alt],[aria-label],[title],[data-caption]"));
    var meta = document.querySelector('meta[name="description"]');
    if (meta) attrEls.push(meta);
  }

  function lookup(dict, text) {
    var key = norm(text);
    var i = INDEX[key];
    return (dict && i !== undefined && dict[i]) ? dict[i] : null;
  }

  function applyLang(lang) {
    if (SUPPORTED.indexOf(lang) < 0) lang = "zh";
    var dict = (lang !== "zh" && window.I18N_T && window.I18N_T[lang]) || null;
    if (!textNodes) collect();

    textNodes.forEach(function (n) {
      if (n.__orig === undefined) n.__orig = n.nodeValue;
      if (!n.__orig || !/\S/.test(n.__orig)) return;
      var tr = lookup(dict, n.__orig);
      n.nodeValue = (tr !== null) ? tr : n.__orig;
    });

    // 导航栏使用精简标签，保证所有语言单行显示
    var navLabels = NAV_LABELS[lang];
    var navLinks = document.querySelectorAll("#site-nav a[data-nav]");
    for (var ni = 0; ni < navLinks.length; ni++) {
      var nk = navLinks[ni].getAttribute("data-nav");
      if (navLabels && navLabels[nk]) navLinks[ni].textContent = navLabels[nk];
    }

    attrEls.forEach(function (el) {
      var isMeta = el.tagName === "META";
      if (isMeta) {
        if (el.__origDesc === undefined) el.__origDesc = el.getAttribute("content");
        var trd = lookup(dict, el.__origDesc);
        if (trd !== null) el.setAttribute("content", trd);
        else if (el.__origDesc !== null) el.setAttribute("content", el.__origDesc);
        return;
      }
      ATTRS.forEach(function (a) {
        if (!el.hasAttribute(a)) return;
        var prop = "__o_" + a.replace("-", "_");
        if (el[prop] === undefined) el[prop] = el.getAttribute(a);
        var tr = lookup(dict, el[prop]);
        el.setAttribute(a, (tr !== null) ? tr : el[prop]);
      });
    });

    if (document.__origTitle === undefined) document.__origTitle = document.title;
    var trt = lookup(dict, document.__origTitle);
    document.title = (trt !== null) ? trt : document.__origTitle;

    // 按语言切换图片：<img data-i18n-src='{"en":"...","ja":"..."}'>
    var srcEls = document.querySelectorAll("[data-i18n-src]");
    for (var si = 0; si < srcEls.length; si++) {
      var se = srcEls[si];
      if (se.__origSrc === undefined) se.__origSrc = se.getAttribute("src");
      var smap = null;
      try { smap = JSON.parse(se.getAttribute("data-i18n-src")); } catch (e) { smap = null; }
      var nextSrc = (smap && lang !== "zh" && smap[lang]) ? smap[lang] : se.__origSrc;
      if (nextSrc && se.getAttribute("src") !== nextSrc) se.setAttribute("src", nextSrc);
    }

    document.documentElement.lang = (lang === "zh") ? "zh-CN" : lang;
    document.documentElement.dir = (lang === "he" || lang === "ar") ? "rtl" : "ltr";
    var sel = document.getElementById("lang-select");
    if (sel && sel.value !== lang) sel.value = lang;
    try { window.localStorage.setItem(STORE, lang); } catch (e) { /* 忽略 */ }
  }

  var selEl = document.getElementById("lang-select");
  if (selEl) {
    selEl.addEventListener("change", function () { applyLang(selEl.value); });
  }
  var saved = null;
  try { saved = window.localStorage.getItem(STORE); } catch (e) { /* 忽略 */ }
  if (saved && saved !== "zh" && SUPPORTED.indexOf(saved) >= 0) applyLang(saved);
  window.boyaApplyLang = applyLang;   // 便于调试/测试
})();
