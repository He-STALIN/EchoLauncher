#![allow(nonstandard_style)]
use std::{
    collections::HashMap,
    env,
    fs
};
use dark_light;
use tracing::{
    error,
    info,
    warn
};
use crate::structs::{
    Config,
    GVM_Settings,
    UI_Style
};


/// Initialization main configuration file and return config data
pub fn init_config() -> Result<Config, String> {
    let mut config_dir = env::current_dir().unwrap();
    config_dir.push("data/config");
    
    // Если папки нет - создаем её
    if !config_dir.exists() {
        fs::create_dir_all(&config_dir).map_err(|e| e.to_string())?;
    }

    load_config()
}

pub fn ensure_default_file() -> Result<Config, String> {
    let mut config_path = env::current_dir().unwrap();
    config_path.push("data/config/config.json");
    
    // Создаем config.json, если его нет
    if !config_path.exists() {
        let default_config = Config{
            version_check: 0,
            ui: UI_Style {
                theme: detect_colorsystem(),
                lang: "en".to_string(),
                accent: "purple".to_string(),
                sidebar_min: false,
                background: HashMap::from([
                    ("type".to_string(), "panorama".to_string()),
                    ("panoram".to_string(), "forest".to_string())
                ])
            },
            accounts: Vec::new(),
            last_account: "".to_string(),
            gvm_settings: GVM_Settings {
                    MaxRAM: 4096, // 4GB
                    MinRAM: 256, // 256MB
                    dev_mode: false,
                    JVMArgs: "".to_string(),
                    Resolution: (-1, -1),
                    Fullscreen: false
                }
        };

        let json = serde_json::to_string_pretty(&default_config).map_err(|e| e.to_string())?;
        fs::write(&config_path, json).map_err(|e| e.to_string())?;
        return Ok(default_config)
    }
    Err("Already exists".to_string())
}

pub fn save_config(data: &Config) -> Result<(), String> {
    let mut conf_path = env::current_dir().unwrap();
    conf_path.push("data/config/config.json");
    if !conf_path.exists() {
        warn!("Could not find `config.json`. Generate...");
        let _ = ensure_default_file();
    }

    let json = serde_json::to_string_pretty(data).map_err(|e| e.to_string())?;
    let result = fs::write(&conf_path, json);
    match result {
        Ok(_) => {
            info!("Configuration saved");
            Ok(())
        }
        Err(err) => {
            let err_msg = format!("Error while saving configuration: {}", err);
            error!(err_msg);
            Err(err_msg)
        }
    }
}

pub fn load_config() -> Result<Config, String> {
    let mut conf_path = env::current_dir().unwrap();
    conf_path.push("data/config/config.json");
    if !conf_path.exists() {
        let warn = "Cannot load config: file not found. Generate default...".to_string();
        warn!("{}", warn);
        let config = ensure_default_file();
        match config {
            Ok(data) => return Ok(data),
            Err(err) => return Err(err)
        }
    }

    let result = fs::read_to_string(&conf_path);
    match result {
        Ok(data) => {
            let config: Config = serde_json::from_str(&*data).map_err(|e| e.to_string())?;
            Ok(config)
        },
        Err(err) => {
            let err_msg = format!("Cannot load configuration: {}", err);
            error!(err_msg);
            Err(err_msg)
        }
    }
}

/// detect the selected color scheme in operating system
pub fn detect_colorsystem() -> String {
    match dark_light::detect() {
        Ok(mode) => {
            match mode {
                dark_light::Mode::Dark | dark_light::Mode::Unspecified => "dark".to_string(),
                dark_light::Mode::Light => "light".to_string(),
            }
        },
        Err(err) => {
            error!("Cannot detect colorsystem: {}", err.to_string());
            "dark".to_string()
        }
    }
}