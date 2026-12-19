/* ============================================================================
   KaguraLinux Official Portal Core Engine (Zero External Dependencies)
   - Authentic 1998 Portal Mode + User Dark/Light Theme Switcher
   - Bilingual TR / EN Switcher + Mobile Directory Drawer
   - Real-Time GitHub Releases API Gating (No 404s)
   - Live Abacus Counters + Discussions BBS Feed + Hardware Wizard + Lightbox
   ============================================================================ */

(function () {
    "use strict";

    var REPO = "Hazeyn0644/KaguraLinux";
    var API_REPO = "https://api.github.com/repos/" + REPO;
    var API_RELEASES = API_REPO + "/releases?per_page=30";
    var API_DISCUSSIONS = API_REPO + "/discussions?per_page=8";
    var ABACUS_BASE = "https://abacus.jasoncameron.dev";
    var ABACUS_NS = "hazeyn0644-kaguralinux";
    var VISIT_KEY = "kagura_visit_counted_v1";
    var THEME_KEY = "kagura_theme";
    var THEME_SOURCE_KEY = "kagura_theme_source";

    var state = {
        lang: "en",
        theme: "light",
        themeSource: "system",
        releases: null,
        fullRelease: null,
        netRelease: null,
        easterCount: 0
    };

    function byId(id) { return document.getElementById(id); }
    function qs(sel, root) { return (root || document).querySelector(sel); }
    function qsa(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

    function showToast(msg) {
        var t = byId("kagura-toast");
        if (!t) return;
        t.textContent = msg;
        t.classList.add("show");
        clearTimeout(t._timer);
        t._timer = setTimeout(function () { t.classList.remove("show"); }, 2400);
    }

    function detectInitialLang() {
        try {
            var saved = localStorage.getItem("kagura_lang");
            if (saved === "tr" || saved === "en") return saved;
        } catch (e) {}
        var nav = (navigator.language || (navigator.languages && navigator.languages[0]) || "en").toLowerCase();
        return nav.indexOf("tr") === 0 ? "tr" : "en";
    }

    function setLang(lang) {
        if (lang !== "tr" && lang !== "en") lang = "en";
        state.lang = lang;
        document.documentElement.setAttribute("data-lang", lang);
        document.documentElement.setAttribute("lang", lang);
        try { localStorage.setItem("kagura_lang", lang); } catch (e) {}
        qsa(".lang-btn").forEach(function (b) {
            b.classList.toggle("active", b.getAttribute("data-set-lang") === lang);
        });
        document.dispatchEvent(new CustomEvent("kagura:langchange", { detail: { lang: lang } }));
    }

    function getSavedTheme() {
        try {
            var saved = localStorage.getItem(THEME_KEY);
            if (saved === "dark" || saved === "light") return saved;
        } catch (e) {}
        return null;
    }

    function getSavedThemeSource() {
        try {
            var src = localStorage.getItem(THEME_SOURCE_KEY);
            if (src === "system" || src === "manual") return src;
        } catch (e) {}
        return null;
    }

    function getSystemTheme() {
        if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
            return "dark";
        }
        return "light";
    }

    function detectInitialTheme() {
        var source = getSavedThemeSource();
        var saved = getSavedTheme();

        if (source === "system") {
            state.themeSource = "system";
            return getSystemTheme();
        }
        if (saved) {
            state.themeSource = "manual";
            return saved;
        }
        state.themeSource = "system";
        return getSystemTheme();
    }

    function applyThemeButtons(activeKey, resolved) {
        qsa(".theme-btn").forEach(function (b) {
            var btnMode = b.getAttribute("data-set-theme");
            var isActive = btnMode === activeKey;
            b.classList.toggle("active", isActive);
            b.setAttribute("aria-pressed", isActive ? "true" : "false");
        });

        var legacyToggle = byId("themeToggle") || byId("theme-toggle");
        if (legacyToggle) {
            legacyToggle.textContent = resolved === "dark" ? "Light" : "Dark";
            legacyToggle.setAttribute("aria-pressed", resolved === "dark" ? "true" : "false");
        }
    }

    function setTheme(mode, options) {
        var opts = options || {};
        var isSystem = mode === "system";
        var resolved = isSystem
            ? getSystemTheme()
            : (mode === "dark" || mode === "light" ? mode : "light");

        state.theme = resolved;
        state.themeSource = isSystem ? "system" : (opts.persist === false ? "system" : "manual");

        document.documentElement.setAttribute("data-theme", resolved);
	if (document.body) document.body.removeAttribute("data-theme");

        try {
            if (isSystem) {
                localStorage.removeItem(THEME_KEY);
                localStorage.setItem(THEME_SOURCE_KEY, "system");
            } else if (opts.persist !== false) {
                localStorage.setItem(THEME_KEY, resolved);
                localStorage.setItem(THEME_SOURCE_KEY, "manual");
            }
        } catch (e) {}

        var activeKey = state.themeSource === "system" ? "system" : resolved;
        applyThemeButtons(activeKey, resolved);
    }

    function initSystemThemeListener() {
        if (!window.matchMedia) return;
        var darkMq = window.matchMedia("(prefers-color-scheme: dark)");
        var onSystemThemeChange = function () {
            if (state.themeSource !== "system" || getSavedThemeSource() === "manual") return;
            setTheme("system", { persist: false });
        };
        if (darkMq.addEventListener) {
            darkMq.addEventListener("change", onSystemThemeChange);
        } else if (darkMq.addListener) {
            darkMq.addListener(onSystemThemeChange);
        }
    }

    function initNavigation() {
        var page = (window.location.pathname.split("/").pop() || "index.html").toLowerCase();
        if (!page || page === "") page = "index.html";

        qsa(".main-nav a, .ms98-subnav a, .ms98-sidebar a").forEach(function (a) {
            var href = (a.getAttribute("href") || "").split("#")[0].toLowerCase();
            if (href) {
                a.classList.toggle("current", href === page);
            }
        });

        if (document.__kaguraClickBound) return;
        document.__kaguraClickBound = true;
        document.addEventListener("click", function (ev) {
            var langBtn = ev.target.closest(".lang-btn");
            if (langBtn) {
                setLang(langBtn.getAttribute("data-set-lang"));
                return;
            }

            var themeBtn = ev.target.closest(".theme-btn");
            if (themeBtn) {
                var requestedTheme = themeBtn.getAttribute("data-set-theme");
                if (requestedTheme === "system") {
                    setTheme("system");
                } else {
                    setTheme(requestedTheme, { persist: true });
                }
                return;
            }

            var toggleBtn = ev.target.closest("#theme-toggle, #themeToggle");
            if (toggleBtn) {
                setTheme(state.theme === "dark" ? "light" : "dark", { persist: true });
            }
        });

        var mBtn = byId("mobile-menu-btn");
        var nav = qs(".ms98-sidebar") || qs(".main-nav");
        if (mBtn && nav) {
            mBtn.addEventListener("click", function () {
                var open = nav.classList.toggle("open");
                mBtn.setAttribute("aria-expanded", open ? "true" : "false");
            });
        }
    }

    function formatStatNumber(n) {
        var num = Math.max(0, Number(n) || 0);
        try {
            return num.toLocaleString("en-US");
        } catch (e) {
            return String(num);
        }
    }

    function initStats() {
        var visitEl = byId("stat-visits");
        var dlEl = byId("stat-downloads");
        var actEl = byId("stat-active");
        var starEl = byId("stat-stars");

        if (visitEl) {
            var alreadyCounted = false;
            try { alreadyCounted = sessionStorage.getItem(VISIT_KEY) === "1"; } catch (e) {}
            var endpoint = alreadyCounted ? "/get/" : "/hit/";
            fetch(ABACUS_BASE + endpoint + ABACUS_NS + "/visits")
                .then(function (r) { return r.ok ? r.json() : null; })
                .then(function (d) {
                    if (d && typeof d.value === "number") {
                        visitEl.textContent = formatStatNumber(d.value);
                        try { sessionStorage.setItem(VISIT_KEY, "1"); } catch (e) {}
                    }
                })
                .catch(function () {});
        }

        if (actEl) {
            fetch(ABACUS_BASE + "/get/" + ABACUS_NS + "/active-systems")
                .then(function (r) { return r.ok ? r.json() : { value: 0 }; })
                .then(function (d) {
                    actEl.textContent = formatStatNumber(d && d.value ? d.value : 0);
                })
                .catch(function () { actEl.textContent = "0"; });
        }

        if (starEl) {
            fetch(API_REPO)
                .then(function (r) { return r.ok ? r.json() : null; })
                .then(function (d) {
                    if (d && typeof d.stargazers_count === "number") {
                        starEl.textContent = formatStatNumber(d.stargazers_count);
                    }
                })
                .catch(function () {});
        }

        if (dlEl) {
            fetch(ABACUS_BASE + "/get/" + ABACUS_NS + "/iso-clicks")
                .then(function (r) { return r.ok ? r.json() : null; })
                .then(function (d) {
                    if (d && typeof d.value === "number" && dlEl.getAttribute("data-gh-loaded") !== "1") {
                        dlEl.textContent = formatStatNumber(d.value);
                    }
                })
                .catch(function () {});
        }
    }

    function trackIsoDownload() {
        fetch(ABACUS_BASE + "/hit/" + ABACUS_NS + "/iso-clicks")
            .then(function (r) { return r.ok ? r.json() : null; })
            .then(function (d) {
                var dlEl = byId("stat-downloads");
                if (d && typeof d.value === "number" && dlEl && dlEl.getAttribute("data-gh-loaded") !== "1") {
                    dlEl.textContent = formatStatNumber(d.value);
                }
            })
            .catch(function () {});
    }

    function isReadyRelease(rel, kind) {
        if (!rel || rel.draft || rel.prerelease) return false;
        var tag = (rel.tag_name || "").toLowerCase();
        var isNet = tag.indexOf("netinstall") === 0;
        if (kind === "netinstall" && !isNet) return false;
        if (kind === "full" && isNet) return false;
        var assets = rel.assets || [];
        for (var i = 0; i < assets.length; i++) {
            if (/\.iso$/i.test(assets[i].name) && assets[i].size > 1024 * 1024) {
                return true;
            }
        }
        return false;
    }

    function pickBestIsoAsset(rel) {
        var assets = rel.assets || [];
        var fallback = null;
        for (var i = 0; i < assets.length; i++) {
            var a = assets[i];
            if (/\.iso$/i.test(a.name)) {
                if (a.name.indexOf(rel.tag_name) !== -1) return a;
                if (!fallback) fallback = a;
            }
        }
        return fallback;
    }

    function pickShaAsset(rel, isoAsset) {
        var assets = rel.assets || [];
        if (isoAsset) {
            for (var i = 0; i < assets.length; i++) {
                if (assets[i].name === isoAsset.name + ".sha256") return assets[i];
            }
        }
        for (var j = 0; j < assets.length; j++) {
            if (/\.sha256$/i.test(assets[j].name)) return assets[j];
        }
        return null;
    }

    function applyReleaseCard(rel, prefix) {
        var pill = byId(prefix + "-status-pill");
        var verEl = byId(prefix + "-version");
        var sizeEl = byId(prefix + "-size");
        var btn = byId(prefix + "-dl-btn");
        var shaBtn = byId(prefix + "-sha-btn");
        var noteEl = byId(prefix + "-build-note");

        if (!rel) {
            if (prefix === "net") {
                if (pill) {
                    pill.className = "status-pill status-building";
                    pill.innerHTML = '<span data-tr>Kapalı Testte • Yakında</span><span data-en>Private Testing • Coming Soon</span>';
                }
                if (sizeEl) sizeEl.textContent = "~465 MB (CD-R <700 MB)";
                if (noteEl) {
                    noteEl.innerHTML = '<span data-tr>NetInstall sürümü şu anda kapalı test aşamasındadır; doğrulama tamamlandığında indirmeye açılacaktır.</span><span data-en>NetInstall is currently in private testing and will unlock for public download once verified.</span>';
                }
            } else {
                if (pill) {
                    pill.className = "status-pill status-building";
                    pill.innerHTML = '<span data-tr>GitHub Actions\'da Derleniyor...</span><span data-en>Building on GitHub Actions...</span>';
                }
                if (noteEl) {
                    noteEl.innerHTML = '<span data-tr>ISO dosyası henüz yayınlanmadı; derleme bittiğinde indirme bağlantısı otomatik açılacaktır.</span><span data-en>ISO asset is currently building; the download button will unlock automatically once published.</span>';
                }
            }
            if (btn) {
                btn.removeAttribute("href");
                btn.classList.add("btn-disabled");
                btn.setAttribute("aria-disabled", "true");
            }
            if (shaBtn) {
                shaBtn.removeAttribute("href");
                shaBtn.classList.add("btn-disabled");
            }
            return;
        }

        var iso = pickBestIsoAsset(rel);
        var sha = pickShaAsset(rel, iso);
        var mb = iso ? Math.round(iso.size / (1024 * 1024)) : 0;

        if (pill) {
            pill.className = "status-pill status-ready";
            pill.innerHTML = '<span data-tr>Hazır • Doğrulandı</span><span data-en>Ready • Verified</span>';
        }
        if (verEl) verEl.textContent = rel.tag_name + (iso ? " (" + iso.name + ")" : "");
        if (sizeEl && mb > 0) {
            sizeEl.textContent = mb >= 1000 ? (mb / 1024).toFixed(2) + " GB" : mb + " MB";
        }
        if (btn && iso) {
            btn.href = iso.browser_download_url;
            btn.classList.remove("btn-disabled");
            btn.removeAttribute("aria-disabled");
            btn.onclick = function () { trackIsoDownload(); };
        }
        if (shaBtn && sha) {
            shaBtn.href = sha.browser_download_url;
            shaBtn.classList.remove("btn-disabled");
        }
        if (noteEl) {
            noteEl.innerHTML = '<span data-tr>Yayın tarihi: ' + (rel.published_at || "").slice(0, 10) + '</span><span data-en>Published: ' + (rel.published_at || "").slice(0, 10) + '</span>';
        }
    }

    function syncReleases() {
        fetch(API_RELEASES)
            .then(function (r) { return r.ok ? r.json() : null; })
            .then(function (list) {
                if (!Array.isArray(list)) return;
                state.releases = list;

                var totalIsoDownloads = 0;
                var fullRel = null;
                var netRel = null;

                list.forEach(function (rel) {
                    (rel.assets || []).forEach(function (a) {
                        if (/\.iso$/i.test(a.name)) totalIsoDownloads += (a.download_count || 0);
                    });
                    if (!fullRel && isReadyRelease(rel, "full")) fullRel = rel;
                    if (!netRel && isReadyRelease(rel, "netinstall")) netRel = rel;
                });

                state.fullRelease = fullRel;
                state.netRelease = netRel;

                var dlEl = byId("stat-downloads");
                if (dlEl && totalIsoDownloads > 0) {
                    dlEl.setAttribute("data-gh-loaded", "1");
                    dlEl.textContent = formatStatNumber(totalIsoDownloads);
                }

                var heroCta = byId("hero-download-btn");
                if (heroCta && fullRel) {
                    var heroIso = pickBestIsoAsset(fullRel);
                    if (heroIso) {
                        heroCta.href = heroIso.browser_download_url;
                        heroCta.classList.remove("btn-disabled");
                        heroCta.innerHTML = '<span data-tr>&#128190; İndir (' + fullRel.tag_name + ' ISO)</span><span data-en>&#128190; Download ' + fullRel.tag_name + ' ISO</span>';
                        heroCta.onclick = function () { trackIsoDownload(); };
                    }
                }

                if (byId("full-status-pill")) applyReleaseCard(fullRel, "full");
                if (byId("net-status-pill")) applyReleaseCard(netRel, "net");

                var liveFeed = byId("live-releases-feed");
                if (liveFeed) renderLiveReleases(liveFeed, list);
            })
            .catch(function () {});
    }

    function renderLiveReleases(container, list) {
        var ready = list.filter(function (r) { return !r.draft && !r.prerelease; }).slice(0, 8);
        if (!ready.length) return;
        var html = '<table class="bbs-table"><thead><tr>' +
            '<th>Tag</th><th>ISO</th><th data-tr>Boyut</th><th data-en>Size</th><th data-tr>İndirme</th><th data-en>Downloads</th>' +
            '</tr></thead><tbody>';
        ready.forEach(function (rel) {
            var iso = pickBestIsoAsset(rel);
            var sizeTxt = iso ? (iso.size >= 1e9 ? (iso.size / 1073741824).toFixed(2) + " GB" : Math.round(iso.size / 1048576) + " MB") : "-";
            var dlTxt = iso ? formatStatNumber(iso.download_count || 0) : "Building";
            var linkCell = iso
                ? '<a href="' + iso.browser_download_url + '" style="color:var(--brand);text-decoration:underline">' + iso.name + '</a>'
                : '<span class="status-pill status-building">Building...</span>';
            html += '<tr><td class="mono"><a href="' + rel.html_url + '" target="_blank" rel="noopener" style="color:var(--brand);font-weight:700">' + rel.tag_name + '</a></td>' +
                '<td>' + linkCell + '</td>' +
                '<td>' + sizeTxt + '</td>' +
                '<td class="mono">' + dlTxt + '</td></tr>';
        });
        html += '</tbody></table>';
        container.innerHTML = html;
    }

    function initLightbox() {
        var cards = qsa(".shot-card[data-full]");
        var ov = byId("kagura-lightbox");
        if (!cards.length || !ov) return;

        var img = byId("lb-img");
        var cap = byId("lb-cap");
        var idx = 0;

        function show(n) {
            idx = (n + cards.length) % cards.length;
            var card = cards[idx];
            img.src = card.getAttribute("data-full");
            var span = state.lang === "tr" ? qs("[data-tr].shot-cap", card) : qs("[data-en].shot-cap", card);
            cap.textContent = span ? span.textContent : (card.getAttribute("data-alt") || "KaguraLinux");
            ov.classList.add("open");
        }

        function close() { ov.classList.remove("open"); }

        cards.forEach(function (c, i) {
            c.addEventListener("click", function () { show(i); });
        });
        var closeBtn = byId("lb-close");
        var prevBtn = byId("lb-prev");
        var nextBtn = byId("lb-next");
        if (closeBtn) closeBtn.addEventListener("click", close);
        if (prevBtn) prevBtn.addEventListener("click", function () { show(idx - 1); });
        if (nextBtn) nextBtn.addEventListener("click", function () { show(idx + 1); });
        ov.addEventListener("click", function (ev) { if (ev.target === ov) close(); });
        document.addEventListener("keydown", function (ev) {
            if (!ov.classList.contains("open")) return;
            if (ev.key === "Escape") close();
            if (ev.key === "ArrowLeft") show(idx - 1);
            if (ev.key === "ArrowRight") show(idx + 1);
        });
    }

    function initReveal() {
        var els = qsa(".reveal");
        if (!els.length) return;
        if (!("IntersectionObserver" in window)) {
            els.forEach(function (e) { e.classList.add("is-in"); });
            return;
        }
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-in");
                    io.unobserve(entry.target);
                }
            });
        }, { threshold: 0.06 });
        els.forEach(function (e) { io.observe(e); });
    }

    function initCopyButtons() {
        qsa(".copy-box").forEach(function (box) {
            var btn = qs(".copy-btn", box);
            if (!btn) return;
            btn.addEventListener("click", function () {
                var clone = box.cloneNode(true);
                var innerBtn = qs(".copy-btn", clone);
                if (innerBtn) innerBtn.remove();
                var text = clone.textContent.trim();
                if (navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(text).then(function () {
                        showToast(state.lang === "tr" ? "Komut panoya kopyalandı!" : "Command copied to clipboard!");
                    });
                }
            });
        });
    }

    function initBootTerminal() {
        var el = byId("hero-boot-term");
        if (!el) return;
        var lines = [
            "$ fastfetch --short",
            "OS: KaguraLinux 1.3.2 (Osakitasann) x86_64",
            "Kernel: Linux 6.12 LTS (zstd + Hybrid BIOS/UEFI)",
            "Desktop: Xfce 4.20 + Chicago95 (Compositing OFF)",
            "Memory: 382 MiB / 2048 MiB (zram + earlyoom)",
            "Turbo: Chicago95 icon mmap cache + XML xfconf (<20ms)",
            "Apps: KaguStore 2.1, KagUpdater (Win98 V2), KaguMon, KaguWine",
            "Creator: Hamza Baybars Boyraz (Hazeyn0644)"
        ];
        var fullText = lines.join("\n");
        var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        if (reduced) {
            el.textContent = fullText;
            return;
        }
        var idx = 0;
        el.innerHTML = '<span id="boot-typed"></span><span class="boot-cursor"></span>';
        var typed = byId("boot-typed");
        function step() {
            if (!typed) return;
            idx = Math.min(fullText.length, idx + 4);
            typed.textContent = fullText.slice(0, idx);
            if (idx < fullText.length) {
                setTimeout(step, 16);
            }
        }
        setTimeout(step, 180);
    }

    function initWizard() {
        var ramSel = byId("wiz-ram");
        var netSel = byId("wiz-net");
        var outBox = byId("wiz-result");
        if (!ramSel || !netSel || !outBox) return;

        function compute() {
            var ram = ramSel.value;
            var net = netSel.value;
            var isTr = state.lang === "tr";

            var title, desc, isoRec;
            if (ram === "2gb") {
                title = isTr ? "Önerilen Profil: Performance (Lite) — ~320-380 MB RAM" : "Recommended Profile: Performance (Lite) — ~320-380 MB RAM";
                desc = isTr
                    ? "Core 2 Duo / 2 GB RAM ve Legacy BIOS makineler için KaguTurbo + zram + earlyoom + KaguMon."
                    : "KaguTurbo + zram + earlyoom + KaguMon tuned for Core 2 Duo / 2 GB RAM & Legacy BIOS.";
            } else if (ram === "4gb") {
                title = isTr ? "Önerilen Profil: Standard (Önerilen) — ~420 MB RAM" : "Recommended Profile: Standard (Recommended) — ~420 MB RAM";
                desc = isTr
                    ? "Günlük Linux kullanımı: KaguStore 2.1 (70+ uygulama), 1998 tarzı KagUpdater, KaguWine (.exe), Audacious Winamp & KaguMon."
                    : "Daily Linux workstation: KaguStore 2.1 (70+ apps), 1998 V2 KagUpdater, KaguWine (.exe), Winamp Audacious & KaguMon.";
            } else {
                title = isTr ? "Önerilen Profil: Modern (Akıcı Masaüstü) — 8+ GB RAM" : "Recommended Profile: Modern (Smooth Desktop) — 8+ GB RAM";
                desc = isTr
                    ? "Gelişmiş masaüstü efektleri, tam ofis/medya paketi + Flatpak/Flathub + KaguWine tam uyumluluk."
                    : "Visual effects enabled, full LibreOffice + VLC + GIMP suite, Flatpak/Flathub & KaguWine ready.";
            }

            if (net === "offline") {
                isoRec = isTr ? "Önerilen Kalıp: Full Live ISO (Çevrimdışı tam kurulum)" : "Recommended ISO: Full Live ISO (Complete offline installer)";
            } else {
                isoRec = isTr ? "Önerilen Kalıp: Full ISO veya NetInstall (<700 MB CD-R)" : "Recommended ISO: Full ISO or NetInstall (<700 MB CD-R)";
            }

            outBox.innerHTML = "<h4>" + title + "</h4><p style='margin:0 0 8px;font-size:13.5px'>" + desc + "</p><p style='margin:0;font-size:13px;font-weight:700;color:var(--brand)'>" + isoRec + "</p>";
        }

        ramSel.addEventListener("change", compute);
        netSel.addEventListener("change", compute);
        document.addEventListener("kagura:langchange", compute);
        compute();
    }

    function initTimelineFilters() {
        var btns = qsa(".tl-filter-btn");
        var items = qsa(".tl-item");
        if (!btns.length || !items.length) return;
        btns.forEach(function (b) {
            b.addEventListener("click", function () {
                var kind = b.getAttribute("data-filter");
                btns.forEach(function (x) { x.classList.toggle("active", x === b); });
                items.forEach(function (it) {
                    it.style.display = (kind === "all" || it.getAttribute("data-kind") === kind) ? "" : "none";
                });
            });
        });
    }

    function initDiscussions() {
        var tbody = byId("bbs-tbody");
        if (!tbody) return;
        fetch(API_DISCUSSIONS)
            .then(function (r) { return r.ok ? r.json() : null; })
            .then(function (list) {
                if (!Array.isArray(list) || !list.length) return;
                tbody.innerHTML = list.map(function (d) {
                    var dt = (d.created_at || "").slice(0, 10);
                    var cat = (d.category && d.category.name) ? d.category.name : "General";
                    var user = (d.user && d.user.login) ? d.user.login : "Hazeyn0644";
                    return '<tr>' +
                        '<td><span class="card-tag" style="margin:0">' + cat + '</span></td>' +
                        '<td><a href="' + d.html_url + '" target="_blank" rel="noopener" style="color:var(--brand);font-weight:700">' + d.title + '</a></td>' +
                        '<td class="mono">' + user + '</td>' +
                        '<td class="mono">' + dt + '</td>' +
                        '<td class="mono">' + (d.comments || 0) + '</td>' +
                        '</tr>';
                }).join("");
            })
            .catch(function () {});
    }

    function triggerEasterEgg() {
        var banner = byId("easter-banner");
        if (banner) banner.classList.add("show");
        showToast("★ OSAKITASANN 1999 CLASSIC MODE! ★");
        for (var i = 0; i < 16; i++) {
            (function (delay) {
                setTimeout(function () {
                    var s = document.createElement("span");
                    s.className = "star-drop";
                    s.textContent = delay % 2 === 0 ? "★" : "✦";
                    s.style.left = Math.floor(Math.random() * 94) + "vw";
                    s.style.color = ["#fde047", "#38bdf8", "#f472b6", "#34d399"][delay % 4];
                    document.body.appendChild(s);
                    setTimeout(function () { s.remove(); }, 2300);
                }, delay * 80);
            })(i);
        }
    }

    function initEasterEgg() {
        var seq = ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft", "ArrowRight", "ArrowLeft", "ArrowRight", "b", "a"];
        var pos = 0;
        document.addEventListener("keydown", function (ev) {
            var k = ev.key.length === 1 ? ev.key.toLowerCase() : ev.key;
            if (k === seq[pos]) {
                pos += 1;
                if (pos === seq.length) {
                    pos = 0;
                    triggerEasterEgg();
                }
            } else {
                pos = 0;
            }
        });
    }

    window.addEventListener("storage", function (ev) {
        if (ev.key === THEME_KEY) {
            if (ev.newValue === "dark" || ev.newValue === "light") {
                setTheme(ev.newValue, { persist: false });
            } else if (ev.newValue === null) {
                setTheme("system");
            }
        }
        if (ev.key === THEME_SOURCE_KEY && (ev.newValue === "system" || ev.newValue === "manual")) {
            if (ev.newValue === "system") {
                setTheme("system");
            }
        }
        if (ev.key === "kagura_lang" && (ev.newValue === "tr" || ev.newValue === "en")) {
            setLang(ev.newValue);
        }
    });

    document.addEventListener("DOMContentLoaded", function () {
        var initialTheme = detectInitialTheme();
        setTheme(state.themeSource === "system" ? "system" : initialTheme, { persist: state.themeSource === "manual" });
        initSystemThemeListener();
        setLang(detectInitialLang());
        initNavigation();
        initStats();
        syncReleases();
        initLightbox();
        initReveal();
        initCopyButtons();
        initBootTerminal();
        initWizard();
        initTimelineFilters();
        initDiscussions();
        initEasterEgg();
    });

    window.KaguraPortal = {
        showToast: showToast,
        getState: function () { return state; }
    };
})();
