import { invoke } from "@tauri-apps/api/core";
import { getCurrentWindow } from "@tauri-apps/api/window";
import { LocaleManager } from "./lang_manager";


async function init() {
    const appWindow = getCurrentWindow();
    const config: AppConfig = await invoke("get_config");
    const LM = new LocaleManager({
        defaultLocale: config.ui.lang,
        fallbackLocale: 'en',
        path: '/i18n'
    });
    await LM.setLocale(config.ui.lang);

    if (config.ui.theme == "light") {
        document.body.classList.add("light");
    }

    const BTNminimize = document.getElementById('Rollup-btn');
    if (BTNminimize) {
        BTNminimize.addEventListener('click', () => {
            appWindow.minimize();
        });
    }
    const BTNresize = document.getElementById('Fullscreen-btn');
    if (BTNresize) {
        BTNresize.addEventListener('click', () => {
            appWindow.toggleMaximize();
        });
    }
    const BTNclose = document.getElementById('Close-btn');
    if (BTNclose) {
        BTNclose.addEventListener('click', () => {
            appWindow.close();
        });
    }

    const collapseBTN = document.getElementById("collapse-sidebar");
    if (collapseBTN) {
        if (config.ui.sidebar_min) {
            document.getElementById("sidebar")?.classList.add("min");
        }
        collapseBTN.addEventListener('click', async () => {
            if (config.ui.sidebar_min) {
                config.ui.sidebar_min = false;
                document.getElementById("sidebar")?.classList.remove("min");
            } else {
                config.ui.sidebar_min = true;
                document.getElementById("sidebar")?.classList.add("min");
            }
            await invoke("sync_config", {nConf: config});
        });
    }

    startCarouselAutoScroll();
}

interface AppConfig {
    version_check: number;
    ui: {
        theme: string;
        lang: string;
        sidebar_min: boolean;
        background: {
            type: string;
            panoram: string | undefined;
            path: string | undefined;
        };
    }
    accounts: string[];
    last_account: string;
    gvm_settings: {
        MaxRAM: number;
        MinRAM: number;
        JVMArgs: string;
        Resolution: [number, number]; // Кортеж (как в Rust)
        Fullscreen: boolean;
    };
}

function startCarouselAutoScroll() {
    const carousel = document.querySelector('.carousel-3d') as HTMLElement;
    const cards = Array.from(document.querySelectorAll('.assembly-card')) as HTMLElement[];
    
    if (!carousel || cards.length === 0) return;

    let currentIndex = 0;
    const delay = 2000; // 4 секунды на одну карточку
    let intervalId: number;

    const scrollToCard = (index: number) => {
        const targetCard = cards[index];
        
        // Вычисляем позицию для центрирования
        const scrollPosition = targetCard.offsetLeft - (carousel.clientWidth / 2) + (targetCard.clientWidth / 2);
        
        carousel.scrollTo({
            left: scrollPosition,
            behavior: 'smooth'
        });
    };

    const startAutoScroll = () => {
        intervalId = window.setInterval(() => {
            // 1. Убираем active с текущей
            cards[currentIndex].classList.remove('active');
            
            // 2. Переходим к следующей (или к первой, если дошли до конца)
            currentIndex = (currentIndex + 1) % cards.length;
            
            // 3. Вешаем active на новую
            cards[currentIndex].classList.add('active');
            
            // 4. Прокручиваем к ней
            scrollToCard(currentIndex);
        }, delay);
    };

    // pause if user set mouse cursor
    carousel.addEventListener('mouseenter', () => {
        clearInterval(intervalId);
    });

    // resume
    carousel.addEventListener('mouseleave', () => {
        startAutoScroll();
    });

    // launch
    startAutoScroll();
}

window.addEventListener("DOMContentLoaded", init);