import { getCurrentWindow } from "@tauri-apps/api/window";
import { initAccountPage } from "./source/content/account_manager";
import { loadNews } from "./source/content/news_content";
import { Config, initConfig, initLangManager, syncConf } from "./source/configuration";
import { apply_accent, initSettings } from "./source/content/settings_manager";


async function init() {
    const appWindow = getCurrentWindow();
    await initConfig();
    await initLangManager();

    if (Config.ui.theme == "light") {
        document.body.classList.add("light");
    }

    apply_accent(Config.ui.accent);

    // ? Setup buttons on decorator
    document.getElementById('Rollup-btn')?.addEventListener('click', () => { appWindow.minimize(); });
    document.getElementById('Fullscreen-btn')?.addEventListener('click', () => { appWindow.toggleMaximize(); });
    document.getElementById('Close-btn')?.addEventListener('click', () => { appWindow.close() });

    const collapseBTN = document.getElementById("collapse-sidebar");
    if (collapseBTN) {
        if (Config.ui.sidebar_min) {
            document.getElementById("sidebar")?.classList.add("min");
        }
        collapseBTN.addEventListener('click', async () => {
            if (Config.ui.sidebar_min) {
                Config.ui.sidebar_min = false;
                document.getElementById("sidebar")?.classList.remove("min");
            } else {
                Config.ui.sidebar_min = true;
                document.getElementById("sidebar")?.classList.add("min");
            }
            await syncConf()
        });
    }

    document.getElementById("sidebar")?.querySelectorAll(".nav-item[data-page]").forEach(elem => {
        elem.addEventListener('click', () => {
            const page_id: string = elem.getAttribute("data-page") ?? "";
            const page = document.getElementById(page_id);
            if (page) {
                document.getElementById("sidebar")?.querySelectorAll(".nav-item").forEach(elem => elem.classList.remove("active"));
                document.querySelectorAll("main").forEach(page => page.classList.add("hidden"));

                elem.classList.add("active");
                page.classList.remove("hidden");
            } else {
                console.error("not found");
            }
        });
    });

    await loadNews();
    await initAccountPage();
    initSettings();

    setTimeout(() => {
        document.getElementById("splash")?.remove();
    }, 500);
}

window.addEventListener("DOMContentLoaded", init);