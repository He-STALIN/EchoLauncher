import { invoke } from "@tauri-apps/api/core";
import { AppConfig } from "./validator/types";
import { LocaleManager } from "./lang_manager";

export let Config: AppConfig;
const listeners = new Set<(c: any)=> void>();

export let LM: LocaleManager;

export async function initConfig() {
    Config = await invoke("get_config");
    notify();
}

export function onConfigChange(fn: (c: any) => void) {
    listeners.add(fn);
    return () => listeners.delete(fn);
}

function notify() {
    for (const fn of listeners) fn(Config);
}

export async function flushConfig() {
    if (!Config) return;
    Config = await invoke("dirty_conf", { conf: Config });
    notify();
}


/** Sync configuration with backend */
export async function syncConf() {
    await invoke("sync_config", { nConf: Config});
}


export async function initLangManager() {
    if (!Config) return;

    LM = new LocaleManager({
        defaultLocale: Config.ui.lang,
        fallbackLocale: 'en',
        path: '/i18n',
    })
    await LM.setLocale(Config.ui.lang);
}