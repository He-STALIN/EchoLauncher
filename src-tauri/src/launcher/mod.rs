#![allow(unused)]
use tauri_plugin_http::{
    reqwest,
    reqwest::{
        Response,
        Error
    }
};
use tracing::{info, error};
use std::{
    fs,
    env,
    path::PathBuf,
    time::{
        SystemTime,
        UNIX_EPOCH
    }
};
use crate::structs::{
    VersionManifest,
    LatestVersion
};

const ONE_DAY_IN_SECS: u64 = 24 * 60 * 60; // 86400 seconds

pub fn parse_manifest(json_str: &str) -> Result<VersionManifest, serde_json::Error> {
    serde_json::from_str(json_str)
}

/// load versions from file
pub fn load_manifest() -> Result<VersionManifest, String> {
    let content = fs::read_to_string("data/config/versions.json").map_err(|e| e.to_string())?;
    parse_manifest(&content).map_err(|e| e.to_string())
}

/// made request to server via reqwest
pub async fn fetch_manifest(url: &str) -> Result<VersionManifest, String> {
    let response: Response = reqwest::get(url).await.map_err(|e| e.to_string())?;
    let response: Response = response.error_for_status().map_err(|e| e.to_string())?;
    
    let text: Result<String, Error> = response.text().await;
    match text {
        Ok(data) => {
            parse_manifest(&*data).map_err(|e| e.to_string())
        },
        Err(error) => {
            let err_msg: String = format!("Error when fetch manifest: {}", error);
            println!("{}", err_msg);
            Err(err_msg)
        }
    }
}

/// check should be update versions list or not
pub fn should_update_manifest(time: u64) -> bool {
    // get current time in seconds from UNIX timestamp
    let now = match SystemTime::now().duration_since(UNIX_EPOCH) {
        Ok(duration) => duration.as_secs(),
        Err(_) => {
            // if system time breaked, update
            return true;
        }
    };

    if time == 0 || now.saturating_sub(time) > ONE_DAY_IN_SECS {
        return true;
    }

    false
}

/// load manifest from servers and save to disk
pub async fn update_manifest() -> Result<(), ()> {
    let urls = [
        "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json",
        "https://bmclapi2.bangbang93.com/mc/game/version_manifest_v2.json",
        "https://fastmcmirror.org/mc/game/version_manifest_v2.json"
    ];
    info!("Fetch manifest from 1st server (MOJANG)...");

    for url in urls {
        match fetch_manifest(url).await {
            Ok(data) => {
                save_manifest(&data);
                // break; 
                return Ok(())
            }
            Err(err) => {
                error!("Error fetch from {}: {}", url, err);
                continue;
            }
        }
    };
    Err(())
}

/// save manifest to disk
pub fn save_manifest(data: &VersionManifest) {
    let temp = serde_json::to_string_pretty(&data).unwrap();

    let mut path = env::current_dir().unwrap();
    path.push(PathBuf::from("data/config/versions.json"));

    fs::write(path, temp);
}