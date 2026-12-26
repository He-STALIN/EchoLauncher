use std::{
    collections::HashMap,
    sync::Mutex
};
use serde::{
    Deserialize,
    Serialize
};
use tracing_appender::non_blocking::{
    NonBlocking,
    WorkerGuard
};



#[derive(Debug, Serialize, Deserialize)]
pub struct VersionManifest {
    pub latest: LatestVersion,
    pub versions: Vec<Version>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct LatestVersion {
    pub release: String,
    pub snapshot: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Version {
    pub id: String,
    #[serde(rename = "type")]
    pub version_type: String, // "release", "snapshot", "old_beta", "old_alpha"
    pub url: String,
    #[serde(rename = "time")]
    pub time: String,
    #[serde(rename = "releaseTime")]
    pub release_time: String,
}

// * Settings

/// Configuration of the launcher
#[derive(Serialize, Deserialize, Clone)]
pub struct Config {
    /// date of last check of versions list
    pub version_check: u64,
    /// settings of UI
    pub ui: UI_Style,
    /// list of accounts
    pub accounts: Vec<Account>,
    /// latest selected account
    pub last_account: String,
    /// global Java VM settings
    pub gvm_settings: GVM_Settings
}

#[derive(Serialize, Deserialize, Clone)]
pub struct GVM_Settings {
    /// max limit of RAM for Java VM (in Mbytes)
    pub MaxRAM: i64,
    /// min limit of RAM for Java VM (in MBytes)
    pub MinRAM: i64,
    /// dev mode for mod developing
    pub dev_mode: bool,
    /// custom arguments for launch
    pub JVMArgs: String,
    /// resolution of game window. Case (-1, -1) - without this argument (auto size)
    pub Resolution: (i64, i64),
    /// open window of game on full screen if true
    pub Fullscreen: bool
}

#[derive(Serialize, Deserialize, Clone)]
pub struct UI_Style {
    /// current theme of launcher
    pub theme: String,
    /// current language of launcher
    pub lang: String,
    /// accent color
    pub accent: String,
    /// minimized sidebar or not
    pub sidebar_min: bool,
    /// background for launcher
    pub background: HashMap<String, String>,
}

pub struct AppDataType {
    pub non_blocking_appender: NonBlocking,
    pub Config: Config
}
pub struct LogGuard(pub Mutex<Option<WorkerGuard>>);

// * Accounts

#[derive(Debug, Serialize, Deserialize, Clone)]
#[serde(tag = "type")] // В JSON будет "type": "offline" или "mojang"
pub enum Account {
    Offline {
        username: String,
        uuid: String,
    },
    Mojang {
        username: String,
        uuid: String,
        access_token: String,
        refresh_token: String,
        expires_at: u64, // Unix timestamp, когда токен протухнет
    },
}

impl Account {
    pub fn uuid(&self) -> &str {
        match self {
            Account::Offline { uuid, .. } => uuid,
            Account::Mojang { uuid, .. } => uuid,
            // Account::Elyby { uuid, .. } => uuid,
        }
    }

    pub fn username(&self) -> &str {
        match self {
            Account::Offline { username, .. } => username,
            Account::Mojang { username, .. } => username,
            // Account::Elyby { username, .. } => username,
        }
    }
}


#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct AccountData {
    pub accounts: Vec<Account>,
    pub last_account: String
}