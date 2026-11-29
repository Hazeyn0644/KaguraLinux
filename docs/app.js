/* ============================================================================
   KaguraLinux Portal Core Engine (Zero External Dependencies)
   - Bilingual TR / EN switcher with automatic navigator.language detection
   - 3 Live Skins (Y2K Aqua / Win95 Teal / Cyber 1999) + Optional CRT overlay
   - Optional Web Audio 90s Synth UI SFX (strictly OFF / muted by default)
   - Real-time GitHub Releases & Assets API gating (prevents 404 links)
   - Abacus live counters (site visits, ISO downloads, active systems, stars)
   - IE 5.5 toolbar navigation, Lightbox, Scroll Reveal, Copy Code, Easter Egg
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

    var state = {
        lang: "en",
        theme: "y2k",
        crt: "off",
        sfx: false,
        releases: null,
        fullRelease: null,
        netRelease: null,
        audioCtx: null,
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

    /* ---- Web Audio 90s Synth (OFF by default) ---- */
    function playTone(freq, dur, type) {
        if (!state.sfx) return;
        try {
            var Ctx = window.AudioContext || window.webkitAudioContext;
            if (!Ctx) return;
            if (!state.audioCtx) state.audioCtx = new Ctx();
            if (state.audioCtx.state === "suspended") state.audioCtx.resume();
            var osc = state.audioCtx.createOscillator();
            var gain = state.audioCtx.createGain();
            osc.type = type || "square";
            osc.frequency.value = freq;
            gain.gain.setValueAtTime(0.035, state.audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.001, state.audioCtx.currentTime + (dur || 0.08));
            osc.connect(gain);
            gain.connect(state.audioCtx.destination);
            osc.start();
            osc.stop(state.audioCtx.currentTime + (dur || 0.08));
        } catch (e) {}
    }

    function playChime() {
        if (!state.sfx) return;
        playTone(523.25, 0.09, "triangle");
        setTimeout(function () { playTone(659.25, 0.09, "triangle"); }, 80);
        setTimeout(function () { playTone(783.99, 0.14, "triangle"); }, 160);
    }

    /* ---- Language (TR / EN) ---- */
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

    /* ---- Themes (y2k / win95 / cyber) & Optional CRT ---- */
    function setTheme(theme) {
        if (["y2k", "win95", "cyber"].indexOf(theme) === -1) theme = "y2k";
        state.theme = theme;
        document.documentElement.setAttribute("data-theme", theme);
        try { localStorage.setItem("kagura_theme", theme); } catch (e) {}
        qsa(".theme-btn").forEach(function (b) {
            b.classList.toggle("active", b.getAttribute("data-set-theme") === theme);
        });
    }

    function setCrt(on) {
        state.crt = on ? "on" : "off";
        document.documentElement.setAttribute("data-crt", state.crt);
        try { localStorage.setItem("kagura_crt", state.crt); } catch (e) {}
        var btn = byId("btn-crt");
        if (btn) btn.classList.toggle("active", on);
    }

    function setSfx(on) {
        state.sfx = !!on;
        try { localStorage.setItem("kagura_sfx", state.sfx ? "on" : "off"); } catch (e) {}
        var btn = byId("btn-sfx");
        if (btn) {
            btn.classList.toggle("active", state.sfx);
            btn.innerHTML = state.sfx ? "&#128266; SFX" : "&#128263; SFX";
        }
        if (state.sfx) playChime();
    }

    /* ---- IE 5.5 Toolbar & Address Bar ---- */
    function initChrome() {
        var page = (window.location.pathname.split("/").pop() || "index.html").toLowerCase();
        if (!page || page === "") page = "index.html";

        qsa(".nav-links a").forEach(function (a) {
            var href = (a.getAttribute("href") || "").toLowerCase();
            a.classList.toggle("current", href === page);
        });

        var sel = byId("addr-select");
        if (sel) {
            for (var i = 0; i < sel.options.length; i++) {
                if (sel.options[i].value.toLowerCase() === page) {
                    sel.selectedIndex = i;
                    break;
                }
            }
            sel.addEventListener("change", function () {
                playTone(620, 0.05);
            });
        }

        var form = byId("addr-form");
        if (form && sel) {
            form.addEventListener("submit", function (ev) {
                ev.preventDefault();
                playTone(720, 0.06);
                window.location.href = sel.value;
            });
        }

        var bBack = byId("nav-back");
        var bFwd = byId("nav-fwd");
        var bReload = byId("nav-reload");
        var bHome = byId("nav-home");
        if (bBack) bBack.addEventListener("click", function () { playTone(440, 0.05); window.history.back(); });
        if (bFwd) bFwd.addEventListener("click", function () { playTone(520, 0.05); window.history.forward(); });
        if (bReload) bReload.addEventListener("click", function () { playTone(600, 0.06); window.location.reload(); });
        if (bHome) bHome.addEventListener("click", function () { playTone(660, 0.06); window.location.href = "index.html"; });

        qsa(".lang-btn").forEach(function (b) {
            b.addEventListener("click", function () {
                playTone(780, 0.05);
                setLang(b.getAttribute("data-set-lang"));
            });
        });

        qsa(".theme-btn").forEach(function (b) {
            b.addEventListener("click", function () {
                playTone(580, 0.05);
                setTheme(b.getAttribute("data-set-theme"));
            });
        });

        var crtBtn = byId("btn-crt");
        if (crtBtn) {
            crtBtn.addEventListener("click", function () {
                playTone(490, 0.06);
                setCrt(state.crt !== "on");
            });
        }

        var sfxBtn = byId("btn-sfx");
        if (sfxBtn) {
            sfxBtn.addEventListener("click", function () {
                setSfx(!state.sfx);
            });
        }
    }

    /* ---- Live Clock in Status Bar ---- */
    function initClock() {
        var el = byId("status-clock");
        if (!el) return;
        function tick() {
            var d = new Date();
            el.textContent = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
        }
        tick();
        setInterval(tick, 15000);
    }

    /* ---- Abacus & GitHub Live Stats ---- */
    function padCounter(n, width) {
        var num = Math.max(0, Number(n) || 0);
        return String(num).padStart(width || 6, "0");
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
                        visitEl.textContent = padCounter(d.value, 6);
                        try { sessionStorage.setItem(VISIT_KEY, "1"); } catch (e) {}
                    }
                })
                .catch(function () {});
        }

        if (actEl) {
            fetch(ABACUS_BASE + "/get/" + ABACUS_NS + "/active-systems")
                .then(function (r) { return r.ok ? r.json() : { value: 0 }; })
                .then(function (d) {
                    actEl.textContent = padCounter(d && d.value ? d.value : 0, 5);
                })
                .catch(function () { actEl.textContent = "00000"; });
        }

        if (starEl) {
            fetch(API_REPO)
                .then(function (r) { return r.ok ? r.json() : null; })
                .then(function (d) {
                    if (d && typeof d.stargazers_count === "number") {
                        starEl.textContent = padCounter(d.stargazers_count, 4);
                    }
                })
                .catch(function () {});
        }

        // Release sync also totals real ISO download counts cleanly
        if (dlEl) {
            fetch(ABACUS_BASE + "/get/" + ABACUS_NS + "/iso-clicks")
                .then(function (r) { return r.ok ? r.json() : null; })
                .then(function (d) {
                    if (d && typeof d.value === "number" && dlEl.getAttribute("data-gh-loaded") !== "1") {
                        dlEl.textContent = padCounter(d.value, 6);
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
                    dlEl.textContent = padCounter(d.value, 6);
                }
            })
            .catch(function () {});
    }

    /* ---- Live GitHub Releases Gating (Never Expose Unready/404 ISO) ---- */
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
                if (sizeEl) {
                    sizeEl.textContent = "~465 MB (CD-R <700 MB)";
                }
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
                    dlEl.textContent = padCounter(totalIsoDownloads, 5);
                }

                // Update Hero primary CTA safely
                var heroCta = byId("hero-download-btn");
                if (heroCta && fullRel) {
                    var heroIso = pickBestIsoAsset(fullRel);
                    if (heroIso) {
                        heroCta.href = heroIso.browser_download_url;
                        heroCta.classList.remove("btn-disabled");
                        heroCta.innerHTML = '<span data-tr>&#128190; İndir (' + fullRel.tag_name + ')</span><span data-en>&#128190; Download (' + fullRel.tag_name + ')</span>';
                        heroCta.onclick = function () { trackIsoDownload(); };
                    }
                }

                // Update download.html cards if present
                if (byId("full-status-pill")) applyReleaseCard(fullRel, "full");
                if (byId("net-status-pill")) applyReleaseCard(netRel, "net");

                // Update releases.html live feed if present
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
            var dlTxt = iso ? String(iso.download_count || 0) : "Building";
            var linkCell = iso
                ? '<a href="' + iso.browser_download_url + '" style="color:var(--link);text-decoration:underline">' + iso.name + '</a>'
                : '<span class="status-pill status-building">Building...</span>';
            html += '<tr><td class="mono"><a href="' + rel.html_url + '" target="_blank" rel="noopener">' + rel.tag_name + '</a></td>' +
                '<td>' + linkCell + '</td>' +
                '<td>' + sizeTxt + '</td>' +
                '<td class="mono">' + dlTxt + '</td></tr>';
        });
        html += '</tbody></table>';
        container.innerHTML = html;
    }

    /* ---- Lightbox Gallery ---- */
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
            playTone(700, 0.04);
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

    /* ---- Scroll Reveal ---- */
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
        }, { threshold: 0.08 });
        els.forEach(function (e) { io.observe(e); });
    }

    /* ---- Copy-to-Clipboard Buttons ---- */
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
                        playTone(880, 0.06);
                        showToast(state.lang === "tr" ? "Komut panoya kopyalandı!" : "Command copied to clipboard!");
                    });
                }
            });
        });
    }

    /* ---- Hero Typewriter Terminal (index.html) ---- */
    function initBootTerminal() {
        var el = byId("hero-boot-term");
        if (!el) return;
        var lines = [
            "$ kagura-boot --verify osakitasann",
            "[ OK ] Debian 13 (Trixie) + i386 multiarch",
            "[ OK ] zram (zstd) & earlyoom initialized",
            "[ OK ] Xfce4 + Chicago95 (use_compositing=false)",
            "$ fastfetch --short",
            "OS: KaguraLinux 1.2.1 (Osakitasann) x86_64",
            "Kernel: Linux 6.12 LTS (Hybrid BIOS + UEFI)",
            "Memory: 382 MiB / 2048 MiB (18%)",
            "Tools: kagura-store (61 apps), KaguraPaint, Mines",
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
            idx = Math.min(fullText.length, idx + 3);
            typed.textContent = fullText.slice(0, idx);
            if (idx < fullText.length) {
                setTimeout(step, 18);
            }
        }
        setTimeout(step, 240);
    }

    /* ---- Hardware Profile Recommender Wizard (download.html) ---- */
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
                    ? "Core 2 Duo / 2 GB RAM ve Legacy BIOS makineler için gölgesiz Xfce + zram + earlyoom + KaguSearch."
                    : "Non-composited Xfce + zram + earlyoom + KaguSearch tuned for Core 2 Duo / 2 GB RAM & Legacy BIOS.";
            } else if (ram === "4gb") {
                title = isTr ? "Önerilen Profil: Standard (Önerilen) — ~420 MB RAM" : "Recommended Profile: Standard (Recommended) — ~420 MB RAM";
                desc = isTr
                    ? "Günlük Linux kullanımı: kagura-store (61+ uygulama), Audacious Winamp, KaguraMines, KaguraPaint, LibreOffice/ofis temeli."
                    : "Daily Linux workstation: kagura-store (61+ apps), Winamp Audacious, KaguraMines, KaguraPaint & media tools.";
            } else {
                title = isTr ? "Önerilen Profil: Modern (Akıcı Masaüstü) — 8+ GB RAM" : "Recommended Profile: Modern (Smooth Desktop) — 8+ GB RAM";
                desc = isTr
                    ? "Pencere efektleri açık, tam ofis/medya paketi + Flatpak & Flathub hazır."
                    : "Smooth window compositing enabled, full LibreOffice + VLC + GIMP suite, Flatpak & Flathub ready.";
            }

            if (net === "offline") {
                isoRec = isTr ? "Önerilen Kalıp: Full Live ISO (Çevrimdışı tam kurulum)" : "Recommended ISO: Full Live ISO (Complete offline installer)";
            } else {
                isoRec = isTr ? "Önerilen Kalıp: NetInstall ISO (<700 MB CD-R uyumlu, ağ üzerinden canlı profil kurulumu)" : "Recommended ISO: NetInstall ISO (<700 MB CD-R fit, live online profile install)";
            }

            outBox.innerHTML = "<h4>" + title + "</h4><p style='margin:0 0 6px;font-size:12.5px'>" + desc + "</p><p style='margin:0;font-size:12px;font-weight:700;color:var(--link)'>" + isoRec + "</p>";
        }

        ramSel.addEventListener("change", function () { playTone(620, 0.05); compute(); });
        netSel.addEventListener("change", function () { playTone(620, 0.05); compute(); });
        document.addEventListener("kagura:langchange", compute);
        compute();
    }

    /* ---- Timeline Filters (releases.html) ---- */
    function initTimelineFilters() {
        var btns = qsa(".tl-filter-btn");
        var items = qsa(".tl-item");
        if (!btns.length || !items.length) return;
        btns.forEach(function (b) {
            b.addEventListener("click", function () {
                playTone(640, 0.05);
                var kind = b.getAttribute("data-filter");
                btns.forEach(function (x) { x.classList.toggle("active", x === b); });
                items.forEach(function (it) {
                    it.style.display = (kind === "all" || it.getAttribute("data-kind") === kind) ? "" : "none";
                });
            });
        });
    }

    /* ---- Community Discussions BBS Table (community.html) ---- */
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
                        '<td><span class="card-tag">' + cat + '</span></td>' +
                        '<td><a href="' + d.html_url + '" target="_blank" rel="noopener" style="color:var(--link);font-weight:700">' + d.title + '</a></td>' +
                        '<td class="mono">' + user + '</td>' +
                        '<td class="mono">' + dt + '</td>' +
                        '<td class="mono">' + (d.comments || 0) + '</td>' +
                        '</tr>';
                }).join("");
            })
            .catch(function () {});
    }

    /* ---- 1999 Osakitasann Easter Egg (Konami or 5 clicks on badge) ---- */
    function triggerEasterEgg() {
        var banner = byId("easter-banner");
        if (banner) banner.classList.add("show");
        playChime();
        showToast("★ WELCOME TO OSAKITASANN 1999 MODE! ★");
        for (var i = 0; i < 18; i++) {
            (function (delay) {
                setTimeout(function () {
                    var s = document.createElement("span");
                    s.className = "star-drop";
                    s.textContent = delay % 2 === 0 ? "★" : "✦";
                    s.style.left = Math.floor(Math.random() * 94) + "vw";
                    s.style.color = ["#fde047", "#74c7ed", "#ff7eb6", "#4dffb8"][delay % 4];
                    document.body.appendChild(s);
                    setTimeout(function () { s.remove(); }, 2300);
                }, delay * 80);
            })(i);
        }
    }

    function initEasterEgg() {
        var badge = qs(".title-badge");
        if (badge) {
            badge.addEventListener("click", function () {
                state.easterCount += 1;
                playTone(500 + state.easterCount * 80, 0.05);
                if (state.easterCount >= 5) {
                    state.easterCount = 0;
                    triggerEasterEgg();
                }
            });
        }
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

    /* ---- Boot ---- */
    document.addEventListener("DOMContentLoaded", function () {
        var savedTheme = "y2k";
        var savedCrt = "off";
        var savedSfx = false;
        try {
            savedTheme = localStorage.getItem("kagura_theme") || "y2k";
            savedCrt = localStorage.getItem("kagura_crt") || "off";
            savedSfx = localStorage.getItem("kagura_sfx") === "on";
        } catch (e) {}

        setTheme(savedTheme);
        setCrt(savedCrt === "on");
        setLang(detectInitialLang());
        state.sfx = savedSfx;
        var sfxBtn = byId("btn-sfx");
        if (sfxBtn) {
            sfxBtn.classList.toggle("active", state.sfx);
            sfxBtn.innerHTML = state.sfx ? "&#128266; SFX" : "&#128263; SFX";
        }

        initChrome();
        initClock();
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
        playTone: playTone,
        showToast: showToast,
        getState: function () { return state; }
    };
})();
