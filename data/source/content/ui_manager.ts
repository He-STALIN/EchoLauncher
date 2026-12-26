// const ACCENTS = {
//     orange: { accent: "#ff6b00", hover: "#ff8c33", contrast: "#fff" },
//     purple: { accent: "#8b5cf6", hover: "#a78bfa", contrast: "#fff" },
//     lime:   { accent: "#84cc16", hover: "#a3e635", contrast: "#0f0f0f" },
// } as const;


export function showPage(page: "home" | "account") {
    document.getElementById("main")?.classList.toggle("hidden", page !== "home");
    document.getElementById("account-page")?.classList.toggle("hidden", page !== "account");
}