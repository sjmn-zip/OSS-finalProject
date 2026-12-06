const feed = document.querySelector("#feed");
const feedCount = document.querySelector("#feed-count");
const feedKeyword = document.querySelector("#feed-keyword");

// 필터 담당의 목록 창구 주소 (데모 통합 이슈 약속, 바뀌면 여기만 수정)
const API_URL = "/api/items";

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
function shortCategory(category) {
  return String(category ?? "").split(" > ")[0];
}

// ① 사진 자리: 사진이 있으면 이미지, 없으면 분류 이름
function createPhoto(item) {
  if (item.photo) {
    return `<img class="card-photo" src="${escapeHtml(item.photo)}" alt="${escapeHtml(item.name)}">`;
  }
  return `<div class="card-photo">${escapeHtml(shortCategory(item.category))}</div>`;
}

// ② 분실물 1개 → 카드 HTML 1개 (칸 이름은 #24 데이터 형식)
function createCard(item) {
  return `
    <article class="card">
      ${createPhoto(item)}
      <div class="card-body">
        <div class="card-badges">
          <span class="badge badge-category">${escapeHtml(shortCategory(item.category))}</span>
          <span class="badge badge-status">보관중</span>
        </div>
        <h3 class="card-title">${escapeHtml(item.name)}</h3>
        <dl class="card-info">
          <div><dt>습득일</dt><dd>${escapeHtml(item.foundDate)}</dd></div>
          <div><dt>보관장소</dt><dd>${escapeHtml(item.storedAt)}</dd></div>
        </dl>
      </div>
      <div class="card-actions">
        <!-- 누르면 지도가 열리는 동작은 지도 담당이 연결 (#12) -->
        <button type="button" class="card-map-button" data-place="${escapeHtml(item.storedAt)}">
          지도 보기
        </button>
      </div>
    </article>
  `;
}

// ③ 카드 목록 그리기 (팀 약속: renderFeed)
function renderFeed(items) {
  feedCount.textContent = items.length;
  if (items.length === 0) {
    feed.innerHTML = `<p class="feed-message">찾는 분실물이 없습니다</p>`;
    return;
  }
  feed.innerHTML = items.map(createCard).join("");
}

// ④ 서버에서 분실물 목록 가져오기 (팀 약속: loadItems)
//    filters 예: { category: "지갑", start: "2026-11-20", end: "2026-12-04", q: "에어팟" }
async function loadItems(filters = {}) {
  const params = new URLSearchParams(filters);
  const response = await fetch(`${API_URL}?${params}`);
  if (!response.ok) {
    throw new Error(`목록을 불러오지 못했습니다 (${response.status})`);
  }
  return await response.json();
}

// 랜딩에서 넘어온 검색어 읽기: feed.html?q=에어팟 → "에어팟"
function getKeywordFromAddress() {
  return (new URLSearchParams(location.search).get("q") ?? "").trim();
}

// ⑤ 시작: 검색어가 있으면 그 조건으로, 없으면 전체 목록
async function start() {
  const keyword = getKeywordFromAddress();
  if (keyword) {
    feedKeyword.textContent = `"${keyword}" 검색 결과`;
    feedKeyword.hidden = false;
  }

  try {
    const items = await loadItems(keyword ? { q: keyword } : {});
    renderFeed(items);
  } catch (error) {
    feedCount.textContent = 0;
    feed.innerHTML = `<p class="feed-message">분실물을 불러오지 못했습니다</p>`;
    console.error(error);
  }
}

start();