import { invoke } from "@tauri-apps/api/core";
import { esc } from "../validator/sequences";
import { Config, flushConfig, LM, onConfigChange, syncConf } from "../configuration";
import { Account } from "../validator/types";

/** Render info about selected account */
function renderProfile() {
    const active = Config.accounts.find(a => a.uuid === Config.last_account) ?? null;

    const avatar = document.getElementById("profile-avatar") as HTMLElement;
    const name = document.getElementById("profile-name") as HTMLElement;
    const badge = document.getElementById("profile-badge") as HTMLElement;
    const uuidEl = document.getElementById("profile-uuid") as HTMLElement;

    if (!active) {
        avatar.textContent = "?";
        name.textContent = "—";
        badge.className = "profile-badge";
        badge.textContent = LM.translate("account.no_selected");
        uuidEl.textContent = "—";
    } else {
        avatar.textContent = active.username.charAt(0).toUpperCase();
        name.textContent = active.username;
        badge.className = `profile-badge type-${active.type}`;
        badge.textContent = LM.translate("account.type_" + active.type.toLowerCase());
        uuidEl.textContent = active.uuid;
    }
}

/**
 * Render the list of accounts on "Account" page
 * @returns null
 */
function renderAccounts() {
    const grid = document.getElementById("accounts-list");
    if (!grid) return;

    const filtered = Config.accounts;

    if (filtered.length === 0) {
        grid.innerHTML = `<div class="empty-state">${LM.translate("account.empty")}</div>`;
        return;
    }

    grid.innerHTML = "";
    for (const acc of filtered) {
        const card = document.createElement("div");
        card.className = "account-card" + (acc.uuid === Config.last_account ? " active" : "");
        card.dataset.uuid = acc.uuid;
        card.innerHTML = `
            <div class="account-avatar">${esc(acc.username.charAt(0).toUpperCase())}</div>
            <div class="account-info">
                <div class="account-name">${esc(acc.username)}</div>
                <div class="account-type type-${acc.type}">${LM.translate("account.type_" + acc.type.toLowerCase())}</div>
            </div>
            <div class="account-actions">
                <button class="account-remove" title="delete">✕</button>
            </div>
        `;

        card.addEventListener("click", async e => {
            e.stopPropagation();
            Config.last_account = acc.uuid;
            await syncConf();
            renderProfile();
            renderAccounts();
        });

        card.querySelector(".account-remove")!.addEventListener("click", async e => {
            e.stopPropagation();
            Config.accounts = Config.accounts.filter(a => a.uuid !== acc.uuid);
            if (Config.last_account === acc.uuid) Config.last_account = "";
            await invoke("remove_account", { uuid: acc.uuid });
            renderProfile();
            renderAccounts();
        });

        card.addEventListener('click', () => {
            (card.querySelector('.account-select') as HTMLButtonElement)!.click();
        });

        grid.appendChild(card);
    }
}

function setupCreate() {
    const toggle = document.getElementById("toggle-create-account");
    const close = document.getElementById("close-create-account");
    const section = document.getElementById("create-account-section");
    const form = document.getElementById("offline-form") as HTMLFormElement | null;
    const input = document.getElementById("offline-username") as HTMLInputElement | null;

    toggle?.addEventListener("click", () => section?.classList.toggle("hidden"));
    close?.addEventListener("click", () => section?.classList.add("hidden"));

    form?.addEventListener("submit", async e => {
        e.preventDefault();
        if (!input) return;
        const username = input.value.trim();
        if (username.length < 3 || username.length > 16) return;

        const acc: Account = await invoke("create_account", { role: "offline", username });
        Config.accounts.push(acc);
        Config.last_account = acc.uuid;
        await flushConfig();

        input.value = "";
        renderProfile();
        renderAccounts();
        section?.classList.add("hidden");
    });
}


/** Init account panel */
export async function initAccountPage() {
    renderProfile();
    renderAccounts();
    setupCreate();
    onConfigChange(renderAccounts);
}