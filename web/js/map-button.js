const feedForMap = document.querySelector("#feed");

feedForMap.addEventListener("click", (event) => {
    const button = event.target.closest(".card-map-button");
    if (!button) {
        return; // 버튼이 아닌 곳을 눌렀으면 무시
    }

    const place = button.dataset.place;
    if (!place) {
        return; // 보관 장소가 비어 있으면 열지 않음
    }

    const url = `/map?place=${encodeURIComponent(place)}`;
    window.open(url, "_blank", "noopener");
})