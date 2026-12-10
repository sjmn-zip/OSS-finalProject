// 필터 입력칸: 검색어·분류·습득일을 고르면 /api/items로 다시 불러온다
// app.js의 loadItems, renderFeed, getKeywordFromAddress를 그대로 사용한다

// 실제 데이터(data 브랜치)에 나오는 대분류
const CATEGORIES = [
  "지갑", "휴대폰", "가방", "전자기기", "카드", "현금", "귀금속", "의류",
  "증명서", "서류", "쇼핑백", "도서용품", "스포츠용품", "컴퓨터",
  "자동차", "유가증권", "산업용품", "무주물", "기타물품", "악기", "유류품",
];

// 입력칸 그리기 (#filters 자리에)
function renderFilterInputs(keyword) {
  const container = document.querySelector("#filters");
  const options = CATEGORIES
    .map((name) => `<option value="${name}">${name}</option>`)
    .join("");

  container.classList.remove("slot");
  container.innerHTML = `
    <form id="filter-form" class="filter-form">
      <input id="filter-q" type="search" placeholder="물품명 검색">
      <select id="filter-category">
        <option value="">전체 분류</option>
        ${options}
      </select>
      <label>습득일 <input id="filter-start" type="date"> 이후</label>
      <button type="reset">초기화</button>
    </form>
  `;
  document.querySelector("#filter-q").value = keyword;
}

// 입력값 모으기 (빈 값은 보내지 않음)
function readFilters() {
  const filters = {
    q: document.querySelector("#filter-q").value.trim(),
    category: document.querySelector("#filter-category").value,
    start: document.querySelector("#filter-start").value,
  };
  return Object.fromEntries(
    Object.entries(filters).filter(([, value]) => value)
  );
}

// 조건으로 다시 불러와서 그리기
async function applyFilters() {
  const filters = readFilters();
  feedKeyword.hidden = !filters.q;
  feedKeyword.textContent = filters.q ? `"${filters.q}" 검색 결과` : "";

  try {
    renderFeed(await loadItems(filters));
  } catch (error) {
    feedCount.textContent = 0;
    feed.innerHTML = `<p class="feed-message">분실물을 불러오지 못했습니다</p>`;
    console.error(error);
  }
}

// 이벤트 연결
let typingTimer;

function setUpFilters() {
  renderFilterInputs(getKeywordFromAddress());
  const form = document.querySelector("#filter-form");

  // 분류·날짜를 바꾸면 바로 적용
  form.addEventListener("change", applyFilters);

  // 검색어는 입력이 멈추고 0.3초 뒤 적용 (글자마다 요청하지 않도록)
  document.querySelector("#filter-q").addEventListener("input", () => {
    clearTimeout(typingTimer);
    typingTimer = setTimeout(applyFilters, 300);
  });

  // Enter를 눌러도 페이지가 새로고침되지 않게
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    applyFilters();
  });

  // 초기화: 값이 지워진 다음에 다시 불러오기
  form.addEventListener("reset", () => setTimeout(applyFilters, 0));
}

setUpFilters();