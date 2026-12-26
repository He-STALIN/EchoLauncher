export interface Account {
    type: "offline" | "mojang" | "elyby";
    username: string;
    uuid: string;
}

export interface AppConfig {
    version_check: number;
    ui: {
        theme: string;
        lang: string;
        sidebar_min: boolean;
        accent: string,
        background: {
            type: string;
            panoram: string | undefined;
            path: string | undefined;
        };
    }
    accounts: Account[];
    last_account: string;
    gvm_settings: {
        dev_mode: boolean;
        MaxRAM: number;
        MinRAM: number;
        JVMArgs: string;
        Resolution: [number, number];
        Fullscreen: boolean;
    };
}