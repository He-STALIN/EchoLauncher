import { LM } from "../configuration";
import { esc } from "../validator/sequences";

interface NewsItem {
    id: string;
    date: string;
    title: string;
    text: string;
    link?: string | null;
    image?: string | null;
}

let newsItems: NewsItem[] = [];
let newsIndex = 0;

export async function loadNews() {
    try {
        const res = await fetch("/assets/news.json");
        if (!res.ok) throw new Error(String(res.status));
        newsItems = await res.json();
    } catch {
        newsItems = [];
    }
    renderNews();
}

function renderNews() {
    const carousel = document.getElementById("news-carousel");
    const dots = document.getElementById("news-dots");
    if (!carousel || !dots) return;

    carousel.innerHTML = "";
    dots.innerHTML = "";

    if (newsItems.length === 0) {
        carousel.innerHTML = `<div class="empty-state" style="flex: 1;">${LM.translate("home.no_news")}</div>`;
        return;
    }

    newsItems.forEach((item, i) => {
        const card = document.createElement("article");
        card.className = "news-card";
        const img = item.image
            ? `style="background-image:url('${esc(item.image)}')"`
            : "";
        card.innerHTML = `
            <div class="news-image" ${img}></div>
            <div class="news-body">
                <div class="news-meta">NEWS • ${esc(item.date)}</div>
                <h3 class="news-title">${esc(item.title)}</h3>
                <p class="news-text">${esc(item.text)}</p>
                ${item.link ? `<a class="news-link" href="${esc(item.link)}" target="_blank" rel="noopener">${LM.translate("home.news_read_more")}</a>` : ""}
            </div>
        `;
        carousel.appendChild(card);

        const dot = document.createElement("button");
        dot.className = "news-dot" + (i === 0 ? " active" : "");
        dot.addEventListener("click", () => scrollNewsTo(i));
        dots.appendChild(dot);
    });
    setupNewsCarousel();
}

function scrollNewsTo(index: number) {
    const carousel = document.getElementById("news-carousel");
    if (!carousel) return;
    const card = carousel.children[index] as HTMLElement | undefined;
    if (!card) return;
    carousel.scrollTo({ left: card.offsetLeft, behavior: "smooth" });
    newsIndex = index;
    updateNewsDots();
}

function updateNewsDots() {
    const dots = document.getElementById("news-dots");
    if (!dots) return;
    Array.from(dots.children).forEach((d, i) => d.classList.toggle("active", i === newsIndex));
}

function setupNewsCarousel() {
    const carousel = document.getElementById("news-carousel");
    const prev = document.getElementById("news-prev");
    const next = document.getElementById("news-next");
    if (!carousel || !prev || !next) return;

    const p = prev.cloneNode(true) as HTMLElement;
    const n = next.cloneNode(true) as HTMLElement;
    prev.replaceWith(p);
    next.replaceWith(n);

    p.addEventListener("click", () => scrollNewsTo((newsIndex - 1 + newsItems.length) % newsItems.length));
    n.addEventListener("click", () => scrollNewsTo((newsIndex + 1) % newsItems.length));

    carousel.addEventListener("scroll", () => {
        const idx = Math.round(carousel.scrollLeft / carousel.clientWidth);
        if (idx !== newsIndex) {
            newsIndex = idx;
            updateNewsDots();
        }
    });
}