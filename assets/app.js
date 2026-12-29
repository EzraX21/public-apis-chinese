/* =========================================================
   公共 API 大全 — 站点脚本（无依赖 vanilla JS，两页共用）
   按"元素存在性"判断当前页面：index.html 渲染首页区块，
   browse.html 渲染筛选列表与 MCP 完整目录。
   所有数据均通过 textContent / createTextNode 写入，杜绝 XSS。
   ========================================================= */
(function () {
  "use strict";

  var D = window.API_DATA;

  /* ---------------- 小工具 ---------------- */

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null && text !== "") node.appendChild(document.createTextNode(String(text)));
    return node;
  }

  function fmt(n) { return Number(n).toLocaleString("en-US"); }

  function safeUrl(u) {
    return typeof u === "string" && /^https?:\/\//i.test(u) ? u : null;
  }

  function setLink(a, url) {
    var safe = safeUrl(url);
    if (safe) {
      a.setAttribute("href", safe);
      a.setAttribute("target", "_blank");
      a.setAttribute("rel", "noopener noreferrer");
    } else {
      a.setAttribute("href", "#");
      a.setAttribute("aria-disabled", "true");
    }
  }

  function debounce(fn, ms) {
    var t = 0;
    return function () {
      var self = this, args = arguments;
      if (t) clearTimeout(t);
      t = setTimeout(function () { t = 0; fn.apply(self, args); }, ms);
    };
  }

  function pill(text, tone, dot) {
    var p = el("span", "pill tone-" + tone);
    if (dot) {
      var d = el("span", "dot");
      d.setAttribute("aria-hidden", "true");
      p.appendChild(d);
    }
    p.appendChild(document.createTextNode(text));
    return p;
  }

  /* ---------------- 徽章 ---------------- */

  var AUTH_LABEL = {
    "No": "无需鉴权",
    "`No`": "无需鉴权",
    "`apiKey`": "需要密钥",
    "`X-Mashape-Key`": "需要密钥",
    "`OAuth`": "OAuth",
    "`User-Agent`": "请求头标识"
  };

  function authPill(raw, labelOverride) {
    var tone = "muted", label;
    if (raw === "No" || raw === "`No`") { tone = "ok"; }
    else if (raw === "`OAuth`") { tone = "indigo"; }
    else if (raw === "`apiKey`" || raw === "`X-Mashape-Key`") { tone = "warn"; }
    if (typeof labelOverride === "string" && labelOverride) {
      label = labelOverride;
    } else if (AUTH_LABEL[raw]) {
      label = AUTH_LABEL[raw];
    } else {
      label = (typeof raw === "string" ? raw.replace(/`/g, "") : "") || "未知";
    }
    return pill(label, tone, true);
  }

  function httpsPill(h) {
    if (h === "Yes") return pill("HTTPS 是", "ok", true);
    if (h === "No") return pill("HTTPS 否", "bad", true);
    return pill("HTTPS 未知", "muted", true);
  }

  function corsPill(s) {
    if (s === "Yes") return pill("CORS 是", "teal", true);
    if (s === "No") return pill("CORS 否", "bad", true);
    return pill("CORS 未知", "muted", true);
  }

  /* ---------------- 导航 ---------------- */

  function initNav() {
    var nav = $(".nav");
    if (nav) {
      var onScroll = function () {
        if (window.scrollY > 16) nav.classList.add("scrolled");
        else nav.classList.remove("scrolled");
      };
      window.addEventListener("scroll", onScroll, { passive: true });
      onScroll();
    }

    var toggle = $(".nav-toggle");
    var menu = $("#navMenu");
    if (toggle && menu) {
      var close = function () {
        menu.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.setAttribute("aria-label", "打开菜单");
      };
      toggle.addEventListener("click", function () {
        var open = menu.classList.toggle("open");
        toggle.setAttribute("aria-expanded", open ? "true" : "false");
        toggle.setAttribute("aria-label", open ? "关闭菜单" : "打开菜单");
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") close();
      });
      $$("a", menu).forEach(function (a) {
        a.addEventListener("click", close);
      });
    }
  }

  /* ---------------- 公共填充 ---------------- */

  function fillStats() {
    if (!D) return;
    $$("[data-stat]").forEach(function (span) {
      var key = span.getAttribute("data-stat");
      if (D.stats && D.stats[key] != null) span.textContent = fmt(D.stats[key]);
    });
    var year = $("#year");
    if (year) year.textContent = String(new Date().getFullYear());
    $$(".foot-updated").forEach(function (s) { s.textContent = D.updated || "—"; });
  }

  function fillFootCats() {
    var box = $("#footCats");
    if (!box || !D || !D.categories) return;
    box.textContent = "";
    D.categories.slice(0, 8).forEach(function (cat) {
      var li = el("li");
      var a = el("a", null, cat.zh);
      a.setAttribute("href", "browse.html?cat=" + encodeURIComponent(cat.zh));
      li.appendChild(a);
      box.appendChild(li);
    });
  }

  /* ---------------- 卡片模板 ---------------- */

  function apiCard(api, featured, idx) {
    var card = el("article", "api-card reveal");
    card.style.setProperty("--i", String(Math.min(idx, 11)));

    var top = el("div", "api-top");
    var h3 = el("h3", "api-name");
    var nameLink = el("a", null, api.n || "未命名 API");
    setLink(nameLink, api.u);
    h3.appendChild(nameLink);
    top.appendChild(h3);
    top.appendChild(authPill(api.a, api.al));
    card.appendChild(top);

    card.appendChild(el("p", "api-desc", api.d || ""));

    if (!featured) {
      var tags = el("div", "api-tags");
      tags.appendChild(httpsPill(api.h));
      tags.appendChild(corsPill(api.s));
      card.appendChild(tags);
    }

    var foot = el("div", "api-foot");
    var catChip = el("a", "chip chip-cat", api.c || "未分类");
    catChip.setAttribute("href", "browse.html?cat=" + encodeURIComponent(api.c || ""));
    catChip.setAttribute("data-cat", api.c || "");
    foot.appendChild(catChip);
    var visit = el("a", "btn btn-sm " + (featured ? "btn-secondary" : "btn-ghost"), "访问官网 ↗");
    setLink(visit, api.u);
    foot.appendChild(visit);
    card.appendChild(foot);

    return card;
  }

  function mcpCard(m) {
    var card = el("article", "mcp-card reveal");

    var h3 = el("h3", "mcp-name");
    var nameLink = el("a", null, m.n || "未命名服务器");
    setLink(nameLink, m.u);
    h3.appendChild(nameLink);
    card.appendChild(h3);

    card.appendChild(el("p", "mcp-desc", m.d || ""));

    var tags = el("div", "mcp-tags");
    tags.appendChild(authPill(m.a));
    if (typeof m.t === "string" && m.t) {
      m.t.split(/[,，]/).forEach(function (part) {
        var t = part.trim();
        if (t) tags.appendChild(pill(t, "code", false));
      });
    }
    card.appendChild(tags);

    if (m.inst && m.inst.length) {
      var inst = el("div", "mcp-inst");
      inst.appendChild(el("span", "mcp-inst-label", "安装渠道"));
      m.inst.forEach(function (x) {
        var a = el("a", "chip chip-link", (x.l || "安装") + " ↗");
        setLink(a, x.u);
        inst.appendChild(a);
      });
      card.appendChild(inst);
    }

    return card;
  }

  function renderMcp(limit) {
    var grid = $("#mcpGrid");
    if (!grid || !D || !D.mcp) return;
    grid.textContent = "";
    var list = limit > 0 ? D.mcp.slice(0, limit) : D.mcp;
    list.forEach(function (m, idx) {
      var card = mcpCard(m);
      card.style.setProperty("--i", String(Math.min(idx, 11)));
      grid.appendChild(card);
    });
  }

  /* ---------------- 首页渲染 ---------------- */

  function renderIndex() {
    var catGrid = $("#catGrid");
    if (catGrid && D && D.categories) {
      catGrid.textContent = "";
      D.categories.forEach(function (cat, idx) {
        var a = el("a", "cat-card reveal");
        a.setAttribute("href", "browse.html?cat=" + encodeURIComponent(cat.zh));
        a.setAttribute("title", cat.zh + "（" + cat.en + "）· " + fmt(cat.count) + " 个 API");
        a.style.setProperty("--i", String(Math.min(idx, 11)));
        var ico = el("span", "cat-ico", cat.icon || "🔗");
        ico.setAttribute("aria-hidden", "true");
        a.appendChild(ico);
        var txt = el("span", "cat-txt");
        txt.appendChild(el("strong", "cat-zh", cat.zh));
        if (cat.en) txt.appendChild(el("span", "cat-en", cat.en));
        a.appendChild(txt);
        a.appendChild(el("span", "cat-count", fmt(cat.count)));
        catGrid.appendChild(a);
      });
    }

    var featGrid = $("#featGrid");
    var featSection = $("#featured");
    if (featGrid && D && D.apis) {
      featGrid.textContent = "";
      var items = (D.featured || [])
        .map(function (i) { return D.apis[i]; })
        .filter(Boolean);
      items.forEach(function (api, idx) {
        featGrid.appendChild(apiCard(api, true, idx));
      });
      if (featSection) featSection.hidden = items.length === 0;
    }

    renderMcp(6);
  }

  /* ---------------- 浏览页 ---------------- */

  function initBrowse() {
    var grid = $("#resultGrid");
    if (!grid || !D || !D.apis) return;

    var form = $("#searchForm");
    var qInput = $("#q");
    var fAuth = $("#fAuth");
    var fHttps = $("#fHttps");
    var fCors = $("#fCors");
    var countEl = $("#resultCount");
    var clearBtn = $("#clearBtn");
    var emptyBox = $("#empty");
    var emptyClear = $("#emptyClear");
    var moreWrap = $("#moreWrap");
    var moreBtn = $("#moreBtn");
    var moreDone = $("#moreDone");
    var catList = $("#catList");

    var PAGE = 60;
    var AUTH_RULES = ["no-key", "key", "oauth"];
    var HTTPS_RULES = ["yes", "no"];
    var CORS_RULES = ["yes", "no", "unknown"];

    var state = { q: "", cat: "", auth: "", https: "", cors: "", shown: PAGE };

    function validCat(zh) {
      if (!zh || !D.categories) return "";
      for (var i = 0; i < D.categories.length; i++) {
        if (D.categories[i].zh === zh) return zh;
      }
      return "";
    }

    // 解析 URL 参数（q / cat / auth / https / cors）
    try {
      var params = new URLSearchParams(location.search);
      state.q = (params.get("q") || "").trim();
      state.cat = validCat(params.get("cat") || "");
      var pa = params.get("auth") || "";
      if (AUTH_RULES.indexOf(pa) > -1) state.auth = pa;
      var ph = params.get("https") || "";
      if (HTTPS_RULES.indexOf(ph) > -1) state.https = ph;
      var pc = params.get("cors") || "";
      if (CORS_RULES.indexOf(pc) > -1) state.cors = pc;
    } catch (e) { /* 极旧环境无 URLSearchParams：忽略，使用默认状态 */ }

    if (qInput) qInput.value = state.q;
    if (fAuth) fAuth.value = state.auth;
    if (fHttps) fHttps.value = state.https;
    if (fCors) fCors.value = state.cors;

    function match(api) {
      if (state.cat && api.c !== state.cat) return false;
      if (state.auth === "no-key" && api.a !== "No") return false;
      if (state.auth === "key" && api.a !== "`apiKey`" && api.a !== "`X-Mashape-Key`") return false;
      if (state.auth === "oauth" && api.a !== "`OAuth`") return false;
      if (state.https === "yes" && api.h !== "Yes") return false;
      if (state.https === "no" && api.h !== "No") return false;
      if (state.cors === "yes" && api.s !== "Yes") return false;
      if (state.cors === "no" && api.s !== "No") return false;
      if (state.cors === "unknown" && api.s !== "Unknown") return false;
      if (state.q) {
        var hay = ((api.n || "") + "\n" + (api.d || "") + "\n" + (api.c || "")).toLowerCase();
        if (hay.indexOf(state.q.toLowerCase()) === -1) return false;
      }
      return true;
    }

    function filtersActive() {
      return !!(state.q || state.cat || state.auth || state.https || state.cors);
    }

    function current() {
      var out = [];
      for (var i = 0; i < D.apis.length; i++) {
        if (match(D.apis[i])) out.push(D.apis[i]);
      }
      return out;
    }

    function syncUrl() {
      var qs = [];
      if (state.q) qs.push("q=" + encodeURIComponent(state.q));
      if (state.cat) qs.push("cat=" + encodeURIComponent(state.cat));
      if (state.auth) qs.push("auth=" + encodeURIComponent(state.auth));
      if (state.https) qs.push("https=" + encodeURIComponent(state.https));
      if (state.cors) qs.push("cors=" + encodeURIComponent(state.cors));
      var search = qs.join("&");
      try {
        history.replaceState(null, "", location.pathname + (search ? "?" + search : "") + location.hash);
      } catch (e) { /* file:// 下部分浏览器抛 SecurityError：静默跳过 */ }
    }

    function syncSidebar() {
      if (!catList) return;
      $$(".cat-item", catList).forEach(function (a) {
        var on = (a.getAttribute("data-cat") || "") === state.cat;
        a.classList.toggle("on", on);
        if (on) a.setAttribute("aria-current", "true");
        else a.removeAttribute("aria-current");
      });
    }

    function syncMore(len) {
      var rest = len - state.shown;
      if (moreBtn) {
        moreBtn.hidden = rest <= 0;
        moreBtn.textContent = rest > 0 ? "加载更多（还有 " + fmt(rest) + " 个）" : "加载更多";
      }
      if (moreDone) {
        moreDone.hidden = !(len > 0 && rest <= 0);
        moreDone.textContent = "已显示全部 " + fmt(len) + " 个";
      }
    }

    function render() {
      var list = current();
      state.shown = PAGE;
      grid.textContent = "";
      var first = Math.min(list.length, PAGE);
      for (var i = 0; i < first; i++) grid.appendChild(apiCard(list[i], false, i));

      if (countEl) countEl.textContent = (filtersActive() ? "找到 " : "共 ") + fmt(list.length) + " 个 API";
      if (clearBtn) clearBtn.hidden = !filtersActive();
      if (emptyBox) emptyBox.hidden = list.length !== 0;
      if (moreWrap) moreWrap.hidden = list.length === 0;
      syncMore(list.length);
      syncSidebar();
      syncUrl();
    }

    function appendMore() {
      var list = current();
      var next = Math.min(list.length, state.shown + PAGE);
      for (var i = state.shown; i < next; i++) grid.appendChild(apiCard(list[i], false, i));
      state.shown = next;
      syncMore(list.length);
    }

    function clearAll() {
      state.q = ""; state.cat = ""; state.auth = ""; state.https = ""; state.cors = "";
      if (qInput) qInput.value = "";
      if (fAuth) fAuth.value = "";
      if (fHttps) fHttps.value = "";
      if (fCors) fCors.value = "";
      render();
    }

    function readControls() {
      if (qInput) state.q = qInput.value.trim();
      if (fAuth) state.auth = fAuth.value;
      if (fHttps) state.https = fHttps.value;
      if (fCors) state.cors = fCors.value;
    }

    // 侧栏分类（窄屏由 CSS 折叠为横向滚动 chips）
    function buildSidebar() {
      if (!catList || !D.categories) return;
      catList.textContent = "";

      var makeItem = function (zh, icon, label, count, href) {
        var a = el("a", "cat-item");
        a.setAttribute("data-cat", zh);
        a.setAttribute("href", href);
        if (icon) {
          var ico = el("span", "cat-ico-s", icon);
          ico.setAttribute("aria-hidden", "true");
          a.appendChild(ico);
        }
        a.appendChild(el("span", "cat-name-s", label));
        a.appendChild(el("span", "cat-count", fmt(count)));
        return a;
      };

      catList.appendChild(makeItem("", "🗂️", "全部分类", D.stats ? D.stats.apis : D.apis.length, "browse.html"));
      D.categories.forEach(function (cat) {
        catList.appendChild(
          makeItem(cat.zh, cat.icon || "🔗", cat.zh, cat.count, "browse.html?cat=" + encodeURIComponent(cat.zh))
        );
      });

      catList.addEventListener("click", function (e) {
        var a = e.target && e.target.closest ? e.target.closest("a.cat-item") : null;
        if (!a || !catList.contains(a)) return;
        e.preventDefault();
        state.cat = a.getAttribute("data-cat") || "";
        render();
      });
    }

    // 事件绑定
    if (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        readControls();
        render();
      });
    }
    if (qInput) {
      qInput.addEventListener("input", debounce(function () {
        readControls();
        render();
      }, 200));
    }
    [fAuth, fHttps, fCors].forEach(function (sel) {
      if (sel) sel.addEventListener("change", function () { readControls(); render(); });
    });
    if (clearBtn) clearBtn.addEventListener("click", clearAll);
    if (emptyClear) emptyClear.addEventListener("click", clearAll);
    if (moreBtn) moreBtn.addEventListener("click", appendMore);

    // 结果卡片上的分类 chip：站内过滤而非跳转
    var prefersReduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    grid.addEventListener("click", function (e) {
      var chip = e.target && e.target.closest ? e.target.closest("a.chip-cat") : null;
      if (!chip || !grid.contains(chip)) return;
      e.preventDefault();
      state.cat = chip.getAttribute("data-cat") || "";
      render();
      var top = $("#resultsTop");
      if (top && top.scrollIntoView) {
        top.scrollIntoView({ behavior: prefersReduce ? "auto" : "smooth", block: "start" });
      }
    });

    buildSidebar();
    render();
  }

  /* ---------------- 启动 ---------------- */

  function init() {
    initNav();

    if (!D || !D.apis) {
      var note = $("#dataNote");
      if (note) note.hidden = false;
      return;
    }

    fillStats();
    fillFootCats();

    if ($("#resultGrid")) {
      initBrowse();
      renderMcp(0);
    } else {
      renderIndex();
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
