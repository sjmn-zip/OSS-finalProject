// ===== 설정 =====
const DATA_URL = "data/sample.json"; // 백엔드 API가 생기면 이 주소만 바꾸면 됩니다
const MAP_URL = "/map";               // Map 파트 라우터 (app/map_router.py) — ?place=보관장소
const PAGE_SIZE = 20;                 // README: 한 페이지 20건

const feed = document.querySelector("#feed");
const countEl = document.querySelector("#feed-count");
const moreBtn = document.querySelector("#more-btn");
const filterForm = document.querySelector("#filter-bar");
const sortSelect = document.querySelector("#feed-sort");
const categorySelect = document.querySelector("#filter-category");

let allItems = [];   // 불러온 전체 목록
let filtered = [];   // 필터를 통과한 목록
let shown = 0;       // 지금 화면에 그린 개수

// HTML 특수문자를 "그냥 글자"로 바꾸기
function escapeHtml(text) {
  return String(text ?? "")
    .replaceAll("&", "&amp;")    // & 를 가장 먼저
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

// "지갑 > 남성용 지갑" → "지갑"
function mainCategory(category) {
  return String(category ?? "").split(">")[0].trim();
}

// "2026-11-20" 또는 "20261120" → "2026.11.20"
function formatDate(date) {
  const digits = String(date ?? "").replace(/\D/g, "");
  if (digits.length !== 8) return String(date ?? "");
  return `${digits.slice(0, 4)}.${digits.slice(4, 6)}.${digits.slice(6, 8)}`;
}

// 비교용: "2026.11.20" / "2026-11-20" → "20261120"
function dateKey(date) {
  return String(date ?? "").replace(/\D/g, "");
}

// ① 사진 자리: 사진이 있으면 이미지, 없으면 "사진" 자리표시
function createPhoto(item) {
  if (item.photo) {
    return `<img class="card-photo" src="${escapeHtml(item.photo)}" alt="${escapeHtml(item.name)}" loading="lazy">`;
  }
  return `<div class="card-photo card-photo--empty">사진</div>`;
}

// 카드 안 정보 한 줄 (값이 없으면 줄을 만들지 않음)
function metaRow(label, value) {
  if (!value) return "";
  return `<dt>${label}</dt><dd>${escapeHtml(value)}</dd>`;
}

// ② 분실물 1개 → 카드 HTML 1개 (Figma: FoundItemCard)
// foundPlace(fdPlace)와 status(csteSteNm)는 상세 API에만 있어서, 값이 있을 때만 보여줍니다.
function createCard(item) {
  const mapHref = `${MAP_URL}?place=${encodeURIComponent(item.storedAt ?? "")}`;
  const status = item.status
    ? `<span class="card-badge card-badge--status">${escapeHtml(item.status)}</span>`
    : "";
  return `
    <article class="card">
      ${createPhoto(item)}
      <div class="card-body">
        <div class="card-badges">
          <span class="card-badge card-badge--category">${escapeHtml(mainCategory(item.category))}</span>
          ${status}
        </div>
        <h3 class="card-title" title="${escapeHtml(item.title || item.name)}">${escapeHtml(item.name)}</h3>
        <dl class="card-meta">
          ${metaRow("습득장소", item.foundPlace)}
          ${metaRow("습득일", formatDate(item.foundDate))}
          ${metaRow("보관장소", item.storedAt)}
        </dl>
      </div>
      <div class="card-actions">
        ${item.storedAt ? `
        <a class="btn-map" href="${escapeHtml(mapHref)}" target="_blank" rel="noopener">
          <svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M12 22s-7-6.4-7-12a7 7 0 0 1 14 0c0 5.6-7 12-7 12Z" fill="currentColor"/><circle cx="12" cy="10" r="2.6" fill="#FFCC00"/></svg>
          지도 보기
        </a>` : ""}
        <span class="card-detail" title="${escapeHtml(item.title)}">상세 정보 ›</span>
      </div>
    </article>
  `;
}

// ③ 카드 목록 그리기 (팀 약속: renderFeed)
function renderFeed(items) {
  if (items.length === 0) {
    feed.innerHTML = `<p class="feed-message">찾는 분실물이 없습니다</p>`;
    return;
  }
  feed.innerHTML = items.map(createCard).join("");
}

// ④ JSON 파일 가져오기 (팀 약속: loadItems)
// parsing/lost_parser.py 결과 형식({items: [...]}) 과 배열 형식 둘 다 받습니다.
async function loadItems() {
  const response = await fetch(DATA_URL);
  if (!response.ok) {
    throw new Error(`파일을 불러오지 못했습니다 (${response.status})`);
  }
  const data = await response.json();
  return Array.isArray(data) ? data : data.items ?? [];
}

// ===== 필터 =====
// 지금은 화면에서 거르고, Filter 파트의 API가 생기면 그쪽 결과를 쓰면 됩니다.
function readFilters() {
  const form = new FormData(filterForm);
  return {
    region: form.get("region") || "",
    category: form.get("category") || "",
    from: dateKey(form.get("from")),
    to: dateKey(form.get("to")),
    q: String(form.get("q") || "").trim().toLowerCase(),
  };
}

function matches(item, f) {
  if (f.region && !String(item.storedAt ?? "").startsWith(f.region)) return false;
  if (f.category && mainCategory(item.category) !== f.category) return false;
  const day = dateKey(item.foundDate);
  if (f.from && day < f.from) return false;
  if (f.to && day > f.to) return false;
  if (f.q) {
    const text = `${item.name ?? ""} ${item.title ?? ""}`.toLowerCase();
    if (!text.includes(f.q)) return false;
  }
  return true;
}

function applyFilters() {
  const f = readFilters();
  const dir = sortSelect.value === "old" ? 1 : -1;
  filtered = allItems
    .filter((item) => matches(item, f))
    .sort((a, b) => dir * dateKey(a.foundDate).localeCompare(dateKey(b.foundDate)));
  shown = Math.min(PAGE_SIZE, filtered.length);
  draw();
}

function draw() {
  countEl.textContent = `${filtered.length.toLocaleString("ko-KR")}건`;
  renderFeed(filtered.slice(0, shown));
  moreBtn.hidden = shown >= filtered.length;
}

// 물품분류 선택지는 데이터에 있는 분류로 채웁니다
function fillCategories(items) {
  const names = [...new Set(items.map((item) => mainCategory(item.category)).filter(Boolean))].sort();
  categorySelect.insertAdjacentHTML(
    "beforeend",
    names.map((name) => `<option value="${escapeHtml(name)}">${escapeHtml(name)}</option>`).join("")
  );
}

// 랜딩에서 넘어온 검색어(?q=)를 검색창에 넣기
function readQuery() {
  const q = new URLSearchParams(location.search).get("q");
  if (q) document.querySelector("#filter-q").value = q;
}

filterForm.addEventListener("submit", (event) => {
  event.preventDefault();
  applyFilters();
});
filterForm.addEventListener("change", applyFilters);
sortSelect.addEventListener("change", applyFilters);
// 달력 아이콘을 숨겼으니, 날짜 칸을 누르면 달력을 열어 줍니다
document.querySelectorAll('input[type="date"]').forEach((input) => {
  input.addEventListener("click", () => input.showPicker?.());
});
moreBtn.addEventListener("click", () => {
  shown = Math.min(shown + PAGE_SIZE, filtered.length);
  draw();
});

// ⑤ 시작: 가져와서 그리기, 실패하면 안내 문구
async function start() {
  readQuery();
  try {
    allItems = await loadItems();
    fillCategories(allItems);
    applyFilters();
  } catch (error) {
    feed.innerHTML = `<p class="feed-message">분실물을 불러오지 못했습니다</p>`;
    console.error(error);
  }
}

start();
