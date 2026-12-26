<div align="center">

<img src="data/icons/icon.png" alt="EchoLauncher" width="128" height="128" />

# EchoLauncher

**Лаунчер для Minecraft**

[![Version](https://img.shields.io/badge/version-0.1.0-8b5cf6?style=flat-square)](https://github.com/He-STALIN/EchoLauncher/releases)
[![Rust](https://img.shields.io/badge/Rust-1.80%2B-orange?style=flat-square&logo=rust)](https://www.rust-lang.org/)
[![Tauri](https://img.shields.io/badge/Tauri-2.x-24c8db?style=flat-square&logo=tauri)](https://tauri.app/)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)

Легкий, быстрый и красивый лаунчер для Minecraft с поддержкой Fabric, NeoForge и Forge.

</div>

---

## Возможности

- **Аккаунты** — система аккаунтов с поддержкой нескольких типов входа.
- **Список версий** — синхронизация манифеста Mojang.
- **Сборки** — собственные экземпляры с иконками, версией и загрузчиком.
- **Локализация** — русский и английский уже из "коробки".
- **Темы и акценты** — тёмная/светлая тема, сменные акцентные цвета.
- **Настройки Java** — лимиты памяти, JVM-аргументы, разрешение окна и полноэкранный режим.
- **Настройки сети** — выбор источника манифеста и ручное обновление списка версий.
- **Современный UI** — Glassmorphism, плавные анимации.

## Сборка из исходников
Требования:
- **Rust** 1.80+ ([rustup](https://rustup.rs/))
- **Node.js** 20+ и npm
- **Tauri CLI** — устанавливается через npm или cargo
- **Windows**: `MSVC Build Tools` (или `mingw64`), `WebView2`
- **Linux**: `webkit2gtk`, `libayatana-appindicator`, `librsvg2-dev`, `libssl-dev`, `build-essential`

Установи зависимости:
```bash
npm install .
```
Запусти
```bash
npm run tauri dev
```


---
<div align="center">

Сделано He-STALIN. Распространяется под лицензией **MIT**

</div>