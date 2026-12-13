#![allow(nonstandard_style, unused)]
use std::{
    env,
    fs,
    sync::{
        Mutex,
        OnceLock
    },
    time::{
        SystemTime,
        UNIX_EPOCH
    }
};
use tauri::{
    Manager,
    command
};
use tracing::{info};
use tracing_subscriber::{
    util::SubscriberInitExt,
    layer::SubscriberExt,
    EnvFilter,
    fmt,
    registry
};
use tracing_appender::{
    non_blocking,
    rolling::{
        RollingFileAppender,
        Rotation,
    }
};

pub mod structs;
pub mod launcher;
pub mod settings;
pub mod account_manager;
pub mod mod_manager;

use structs::{
    VersionManifest,
    Config,
    AppDataType,
    LogGuard
};
use settings::{
    init_config,
    save_config
};
use crate::launcher::{
    load_manifest,
    should_update_manifest,
    update_manifest
};

pub static AppData: OnceLock<Mutex<AppDataType>> = OnceLock::new();

#[cfg_attr(mobile, tauri::mobile_entry_point)]
/// launch main program
pub async fn run() {
    let mut logs = env::current_dir().unwrap();
    logs.push("logs");
    if !logs.exists() { let _ = fs::create_dir_all(&logs); }
    
    let appender = RollingFileAppender::builder()
        .rotation(Rotation::DAILY)
        .max_log_files(10) // 10 last files
        .filename_prefix("echolauncher")
        .filename_suffix(".log") // <date>.log
        .build(&logs)
        .expect("Failed to set up log rotating");

    let (non_blocking_appender, guard) = non_blocking(appender);
    let non_blocking_appender_state = non_blocking_appender.clone();
    let FileHandler =  fmt::layer().with_writer(move || non_blocking_appender.clone()).with_ansi(false);
    let StreamHandler = fmt::layer().with_writer(std::io::stdout).with_target(true);
    registry().with(EnvFilter::new("info")).with(StreamHandler).with(FileHandler).init();

    info!("Preparing...");
    let mut config: Config = match init_config() {
        Ok(conf) => conf,
        Err(_) => {
            settings::ensure_default_file().unwrap()
        }
    };

    if should_update_manifest(config.version_check) {
        update_manifest().await;
        config.version_check = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs();
        save_config(&config);
    }

    AppData.set(Mutex::new(AppDataType {
        non_blocking_appender: non_blocking_appender_state,
        Config: config
    }));

    info!("Launching WebView window...");
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_http::init())
        .setup(|app| {
            app.manage(LogGuard(Mutex::new(Some(guard))));

            Ok(())
        })
        .invoke_handler(tauri::generate_handler![get_config, sync_config, get_versions])
        .build(tauri::generate_context!())
        .expect("Error while build tauri application")
        .run(|app_handle, event| {
            if let tauri::RunEvent::Exit = event {
                info!("Close launcher...");
                let data = AppData.get().unwrap().lock().unwrap();
                save_config(&data.Config.clone());

                if let Some(guard) = app_handle.state::<LogGuard>().0.lock().unwrap().take() {
                    drop(guard); // drop log buffer
                }
            }
        });
}

#[command]
/// return the config
fn get_config() -> Config {
    AppData.get().unwrap().lock().unwrap().Config.clone()
}

#[command]
fn sync_config(n_conf: Config) {
    AppData.get().unwrap().lock().unwrap().Config = n_conf;
    info!("Synced config");
}

#[command]
fn get_versions() -> VersionManifest {
    load_manifest().unwrap()
}