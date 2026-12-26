// import { invoke } from "@tauri-apps/api/core";
import { getVersion } from "@tauri-apps/api/app";
import { Config, LM } from "../configuration";

const ACCENTS: Record<string, { accent: string; soft: string; border: string; glow: string }> = {
    purple: { accent: "#8b5cf6", soft: "rgba(139,92,246,0.18)", border: "rgba(139,92,246,0.45)", glow: "rgba(139,92,246,0.3)" },
    orange: { accent: "#ff6b00", soft: "rgba(255,107,0,0.18)", border: "rgba(255,107,0,0.45)", glow: "rgba(255,107,0,0.3)" },
    lime:   { accent: "#84cc16", soft: "rgba(132,204,22,0.18)", border: "rgba(132,204,22,0.45)", glow: "rgba(132,204,22,0.3)" },
};

export function apply_accent(name: string) {
    const a = ACCENTS[name] ?? ACCENTS.purple;
    const root = document.documentElement.style;
    root.setProperty("--accent", a.accent);
    root.setProperty("--accent-soft", a.soft);
    root.setProperty("--accent-border", a.border);
    root.setProperty("--accent-glow", a.glow);
}

function apply_theme(theme: string) {
    document.body.classList.toggle("light", theme === "light");
}

let flush_timer: number | null = null;
function schedule_flush() {
    if (flush_timer) window.clearTimeout(flush_timer);
    // flush_timer = window.setTimeout(async () => {
    //     flush_timer = null;
    //     await flushConfig();
    // }, 400);
}

/** Загрузить значения из конфига в контролы. */
export function load_settings_to_dom() {
    (document.getElementById("setting-lang") as HTMLSelectElement).value = Config.ui.lang;
    (document.getElementById("setting-dev-mode") as HTMLInputElement).checked = !!(Config.ui as any).dev_mode;

    (document.getElementById("setting-theme") as HTMLSelectElement).value = Config.ui.theme;
    (document.getElementById("setting-accent") as HTMLSelectElement).value = (Config.ui as any).accent ?? "purple";

    const bg = Config.ui.background ?? {};
    (document.getElementById("setting-bg-type") as HTMLSelectElement).value = bg.type ?? "panorama";
    (document.getElementById("setting-bg-value") as HTMLInputElement).value =
        bg.type === "img" ? (bg.path ?? "") : (bg.panoram ?? "");

    const j = Config.gvm_settings;
    (document.getElementById("mem-max-number") as HTMLInputElement).value = String(j.MaxRAM);
    (document.getElementById("mem-min-number") as HTMLInputElement).value = String(j.MinRAM);
    (document.getElementById("setting-jvm-args") as HTMLInputElement).value = j.JVMArgs;
    (document.getElementById("setting-res-x") as HTMLInputElement).value = String(j.Resolution[0]);
    (document.getElementById("setting-res-y") as HTMLInputElement).value = String(j.Resolution[1]);
    (document.getElementById("setting-fullscreen") as HTMLInputElement).checked = j.Fullscreen;
}

/** Переключение вкладок. */
function setup_tabs() {
    const nav = document.getElementById("settings-nav");
    if (!nav) return;

    nav.querySelectorAll<HTMLElement>(".settings-tab").forEach(tab => {
        tab.addEventListener("click", () => {
            const key = tab.dataset.settings;
            if (!key) return;

            nav.querySelectorAll(".settings-tab").forEach(t => t.classList.remove("active"));
            tab.classList.add("active");

            document.getElementById(`title-${key}`)?.scrollIntoView({ behavior: 'smooth'});
        });
    });
}

/** Привязка контролов к конфигу. */
function setup_handlers() {
    const $ = (id: string) => document.getElementById(id) as HTMLInputElement | HTMLSelectElement | null;

    // Язык
    $("setting-lang")?.addEventListener("change", (e) => {
        const value = (e.target as HTMLSelectElement).value;
        Config.ui.lang = value;
        schedule_flush();
        LM.setLocale(value) // если доступен из main, либо подписка на onConfigChange
    });

    // Dev mode
    $("setting-dev-mode")?.addEventListener("change", (e) => {
        const checked = (e.target as HTMLInputElement).checked;
        Config.gvm_settings.dev_mode = checked;
        schedule_flush();
    });

    // Theme
    $("setting-theme")?.addEventListener("change", (e) => {
        const value = (e.target as HTMLSelectElement).value;
        apply_theme(value);
        Config.ui.theme = value;
        schedule_flush();
    });

    // Accent
    $("setting-accent")?.addEventListener("change", (e) => {
        const value = (e.target as HTMLSelectElement).value;
        apply_accent(value);
        Config.ui.accent = value;
        schedule_flush();
    });

    // Background: type + value
    const bgType = $("setting-bg-type") as HTMLSelectElement | null;
    const bgValue = $("setting-bg-value") as HTMLInputElement | null;

    const sync_bg = () => {
        if (!bgType || !bgValue) return;
        const type = bgType.value;
        const val = bgValue.value;
        const bg = {
            ...Config.ui.background,
            type
        };
        if (type === "img") bg.path = val;
        else if (type === "panorama") bg.panoram = val;
        bgValue.disabled = type === "dynamic";
        Config.ui.background = bg;
        schedule_flush();
    };

    bgType?.addEventListener("change", sync_bg);
    bgValue?.addEventListener("input", sync_bg);

    // Java: MaxRAM/MinRAM
    const max_ram = $("mem-max-number") as HTMLInputElement | null;
    const min_ram = $("mem-min-number") as HTMLInputElement | null;

    const validate_ram = () => {
        if (!max_ram || !min_ram) return false;
        const max = Number(max_ram.value);
        const min = Number(min_ram.value);
        const ok = Number.isFinite(max) && Number.isFinite(min) && max >= 256 && min >= 256 && min <= max;
        max_ram.classList.toggle("invalid", !ok);
        min_ram.classList.toggle("invalid", !ok);
        return ok;
    };

    const on_ram = () => {
        if (!validate_ram()) return;
        const max = Number(max_ram!.value);
        const min = Number(min_ram!.value);
        Config.gvm_settings.MinRAM = min;
        Config.gvm_settings.MaxRAM = max;
        schedule_flush();
    };

    max_ram?.addEventListener("input", on_ram);
    min_ram?.addEventListener("input", on_ram);

    // JVMArgs
    $("setting-jvm-args")?.addEventListener("input", (e) => {
        const value = (e.target as HTMLInputElement).value;
        Config.gvm_settings.JVMArgs = value;
        schedule_flush();
    });

    // Resolution
    const res_x = $("setting-res-x") as HTMLInputElement | null;
    const res_y = $("setting-res-y") as HTMLInputElement | null;

    const validate_res = () => {
        if (!res_x || !res_y) return false;
        const x = Number(res_x.value);
        const y = Number(res_y.value);
        const ok = Number.isFinite(x) && Number.isFinite(y) && (
            (x === -1 && y === -1) || (x > 0 && y > 0)
        );
        res_x.classList.toggle("invalid", !ok);
        res_y.classList.toggle("invalid", !ok);
        return ok;
    };

    const on_res = () => {
        if (!validate_res()) return;
        const x = Number(res_x!.value);
        const y = Number(res_y!.value);
        Config.gvm_settings.Resolution = [x, y];
        schedule_flush();
    };

    res_x?.addEventListener("input", on_res);
    res_y?.addEventListener("input", on_res);

    // Fullscreen
    $("setting-fullscreen")?.addEventListener("change", (e) => {
        const checked = (e.target as HTMLInputElement).checked;
        Config.gvm_settings.Fullscreen = checked;
        schedule_flush();
    });

    // Обновить список версий
    // $("btn-update-versions")?.addEventListener("click", async (e) => {
    //     const btn = e.target as HTMLButtonElement;
    //     btn.disabled = true;
    //     try {
    //         // const new_cfg = await invoke<typeof getConfig()>("refresh_versions", { force: true });
    //         // если в config_store есть setConfig — обновить; иначе initConfig()
    //         // setConfig(new_cfg);
    //         console.info("versions updated"); // new_cfg?.version_check
    //     } catch (err) {
    //         console.error("update failed", err);
    //     } finally {
    //         btn.disabled = false;
    //     }
    // });

    // about
    (async () => {
        try {
            const v = await getVersion();
            const el = document.getElementById("about-version");
            if (el) el.textContent = `v${v}`;
        } catch { /* ignore */ }

        const gh = "https://github.com/He-STALIN/EchoLauncher";
        document.getElementById("btn-open-github")?.addEventListener("click", () => window.open(gh, "_blank"));
        document.getElementById("btn-open-issues")?.addEventListener("click", () => window.open(`${gh}/issues`, "_blank"));
        document.getElementById("btn-open-license")?.addEventListener("click", () => window.open(`${gh}/blob/main/LICENSE`, "_blank"));
    })();
}

function initMemoryUI() {
    const modeWrap = document.getElementById("mem-mode");
    const minRange = document.getElementById("mem-min-range") as HTMLInputElement;
    const maxRange = document.getElementById("mem-max-range") as HTMLInputElement;
    const minNumber = document.getElementById("mem-min-number") as HTMLInputElement;
    const maxNumber = document.getElementById("mem-max-number") as HTMLInputElement;
    const presets = document.getElementById("mem-presets");
    const barFill = document.getElementById("mem-bar-fill");
    const freeText = document.getElementById("mem-free-text");
    const allocatedText = document.getElementById("mem-allocated-text");

    function clamp(v: number, min: number, max: number) {
        return Math.min(max, Math.max(min, v));
    }

    function syncFromSliders() {
        let min = Number(minRange.value);
        let max = Number(maxRange.value);

        if (min > max) min = max;
        minRange.value = String(min);
        minNumber.value = String(min);
        maxNumber.value = String(max);

        allocatedText!.textContent =
            `${(min / 1024).toFixed(0)} MB – ${(max / 1024).toFixed(2)} GB`;

        // пример полосы: доля от условного максимума (32 ГБ)
        const pct = clamp((max / 32768) * 100, 0, 100);
        barFill!.style.width = `${pct}%`;

        // активный пресет
        presets?.querySelectorAll<HTMLElement>(".mem-preset").forEach(btn => {
            btn.classList.toggle("active", Number(btn.dataset.mb) === max);
        });
    }

    function setMode(mode: string) {
        modeWrap?.querySelectorAll<HTMLElement>(".mem-mode-btn").forEach(btn => {
            btn.classList.toggle("active", btn.dataset.mode === mode);
        });

        const disabled = mode !== "manual";
        minRange.disabled = disabled;
        maxRange.disabled = disabled;
        minNumber.disabled = disabled;
        maxNumber.disabled = disabled;
    }

    modeWrap?.addEventListener("click", (e) => {
        const btn = (e.target as HTMLElement).closest(".mem-mode-btn") as HTMLElement | null;
        if (!btn) return;
        setMode(btn.dataset.mode ?? "manual");
    });

    const onInput = () => syncFromSliders();
    minRange.addEventListener("input", onInput);
    maxRange.addEventListener("input", onInput);
    minNumber.addEventListener("change", () => {
        minRange.value = String(clamp(Number(minNumber.value), 256, Number(maxRange.value)));
        syncFromSliders();
    });
    maxNumber.addEventListener("change", () => {
        maxRange.value = String(clamp(Number(maxNumber.value), 256, 32768));
        syncFromSliders();
    });

    presets?.addEventListener("click", (e) => {
        const btn = (e.target as HTMLElement).closest(".mem-preset") as HTMLElement | null;
        if (!btn) return;
        const mb = Number(btn.dataset.mb);
        maxRange.value = String(mb);
        if (Number(minRange.value) > mb) minRange.value = String(mb);
        syncFromSliders();
    });

    // заглушка свободной памяти (потом заменишь на invoke("get_memory_info"))
    freeText!.textContent = "3.81 GB / 15.94 GB";

    setMode("manual");
    syncFromSliders();
}

function setupSettingsScrollSpy() {
    const nav = document.getElementById("settings-nav");
    const scrollRoot = document.querySelector<HTMLElement>(".settings-panels");
    if (!nav || !scrollRoot) return;

    const tabs = Array.from(nav.querySelectorAll<HTMLElement>(".settings-tab"));
    const panels = Array.from(scrollRoot.querySelectorAll<HTMLElement>(".settings-panel"));
    if (panels.length === 0) return;

    const setActive = (key: string) => {
        tabs.forEach(tab => tab.classList.toggle("active", tab.dataset.settings === key));
    };

    // чтобы observer не перебивал активный таб во время плавного скролла после клика
    let clickLock = false;

    const observer = new IntersectionObserver((entries) => {
        if (clickLock) return;

        // берём секцию, которая пересекается сильнее всего
        const visible = entries
            .filter(e => e.isIntersecting)
            .sort((a, b) => b.intersectionRatio - a.intersectionRatio);

        if (visible.length > 0) {
            const id = visible[0].target.id.replace("settings-", "");
            setActive(id);
        }
    }, {
        root: scrollRoot,
        threshold: [0.25, 0.5, 0.75],
        rootMargin: "-10% 0px -50% 0px",
    });

    panels.forEach(p => observer.observe(p));

    // блокировка observer на время программного скролла
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            const key = tab.dataset.settings;
            if (key) setActive(key);
            clickLock = true;
            window.setTimeout(() => { clickLock = false; }, 500);
        });
    });
}

export function initSettings() {
    setup_tabs();
    setup_handlers();
    setupSettingsScrollSpy();
    load_settings_to_dom();
    initMemoryUI();

    // При уходе со страницы/закрытии — принудительный flush
    // window.addEventListener("beforeunload", () => { void flushConfig(); });
}