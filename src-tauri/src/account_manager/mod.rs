use uuid::Uuid;

use crate::structs::Account;

/// Generate offline account
pub fn create_offline_account(username: &str) -> Account {
    // Generating UUID v3 (MD5)
    let uuid = Uuid::new_v3(&Uuid::NAMESPACE_OID, username.as_bytes()).to_string();
    
    Account::Offline {
        username: username.to_string(),
        uuid,
    }
}