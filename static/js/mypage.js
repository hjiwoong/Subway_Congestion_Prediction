const TARGET_STATIONS = [
  "잠실역","홍대입구역","강남역","구로디지털단지역","신림역",
  "삼성역","성수역","선릉역","을지로입구역","신도림역"
];
const token = localStorage.getItem("access_token");
let mySuggestions = [];
let favoriteStations = [];

if (!token) {
  alert("로그인이 필요한 페이지입니다.");
  location.href = "/static/login.html";
  throw new Error("로그인이 필요합니다.");
}

function getJson(key, fallback = []) {
  try {
    const value = JSON.parse(localStorage.getItem(key));
    return value ?? fallback;
  } catch {
    return fallback;
  }
}
function setJson(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
}
function normalizeLevel(level = "") {
  return level.replaceAll(" ", "");
}

const user = {
  name: localStorage.getItem("user_name") || "사용자",
  email: localStorage.getItem("user_email") || "로그인 정보 없음",
  role: localStorage.getItem("user_role") || "user"
};

function renderProfile() {
  document.getElementById("profileName").textContent = user.name;
  document.getElementById("profileEmail").textContent = user.email;
  document.getElementById("profileRole").textContent =
    user.role === "admin" ? "관리자" : "일반회원";
}

renderProfile();

const stationSelect = document.getElementById("suggestionStation");
stationSelect.innerHTML += TARGET_STATIONS.map(name =>
  `<option value="${name}">${name}</option>`
).join("");

const favoriteStationSelect = document.getElementById("favoriteStationSelect");
favoriteStationSelect.innerHTML += TARGET_STATIONS.map(name =>
  `<option value="${name}">${name}</option>`
).join("");

function renderCounts() {
  const history = getJson("prediction_history");

  document.getElementById("profileHistoryCount").textContent =
    `${history.length}건`;

  document.getElementById("profileFavoriteCount").textContent =
    `${favoriteStations.length}개`;

  document.getElementById("profileSuggestionCount").textContent =
    `${mySuggestions.length}건`;

  document.getElementById("summaryHistory").textContent =
    history.length;

  document.getElementById("summaryFavorite").textContent =
    favoriteStations.length;

  document.getElementById("summarySuggestion").textContent =
    mySuggestions.length;
}

function renderHistory() {
  const container = document.getElementById("historyContainer");
  const history = getJson("prediction_history");

  if (!history.length) {
    container.innerHTML = `
      <div class="empty-box">
        <i class="bi bi-clock-history"></i>
        <strong>저장된 예측 기록이 없습니다.</strong>
        <p class="mb-0 mt-2">혼잡도를 예측하면 최근 기록이 여기에 표시됩니다.</p>
      </div>`;
    return;
  }

  container.innerHTML = `<div class="history-list">${history.slice(0, 10).map((item, index) => `
    <article class="history-item">
      <div>
        <div class="history-station">${item.station_name || item.station || "-"}</div>
        <div class="history-meta">${item.calculation_basis || "혼잡도 예측"}</div>
      </div>
      <div class="history-meta">${item.target_date || item.date || "-"}</div>
      <div class="history-meta">${String(item.hour ?? "-").padStart(2, "0")}:00</div>
      <div>
        <span class="level-badge level-${normalizeLevel(item.congestion_level)}">
          ${item.congestion_level || "-"}
        </span>
      </div>
      <button class="history-delete" type="button" data-history-index="${index}" title="삭제">
        <i class="bi bi-trash3"></i>
      </button>
    </article>`).join("")}</div>`;

  container.querySelectorAll("[data-history-index]").forEach(button => {
    button.addEventListener("click", () => {
      const next = getJson("prediction_history");
      next.splice(Number(button.dataset.historyIndex), 1);
      setJson("prediction_history", next);
      renderAll();
    });
  });
}

function renderFavorites() {
  const container = document.getElementById("favoriteContainer");

  if (!favoriteStations.length) {
    container.innerHTML = `
      <div class="empty-box">
        <i class="bi bi-star"></i>
        <strong>등록한 관심 역이 없습니다.</strong>
        <p class="mb-0 mt-2">자주 이용하는 역을 저장해 빠르게 예측해 보세요.</p>
      </div>`;
    return;
  }

  container.innerHTML = `<div class="favorite-grid">${favoriteStations.map(station => `
    <div class="favorite-item">
      <a href="/predict?station=${encodeURIComponent(station.station_name)}">
        <strong>${station.station_name}</strong>
        <small>혼잡도 예측하기</small>
      </a>
      <button
        class="favorite-remove"
        type="button"
        data-favorite-id="${station.id}"
        title="관심 역 삭제"
      >
        <i class="bi bi-x-lg"></i>
      </button>
    </div>`).join("")}</div>`;

  container.querySelectorAll("[data-favorite-id]").forEach(button => {
    button.addEventListener("click", () => {
      deleteFavorite(button.dataset.favoriteId);
    });
  });
}

function showFavoriteNotice(message, type) {
  const notice = document.getElementById("favoriteNotice");
  notice.textContent = message;
  notice.className = `notice show ${type}`;
}

async function loadFavorites() {
  try {
    const response = await fetch("/favorites", {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      let message = "관심 역을 불러오지 못했습니다.";

      try {
        const errorData = await response.json();
        message = errorData.detail || message;
      } catch (_) {}

      throw new Error(message);
    }

    favoriteStations = await response.json();
  } catch (error) {
    console.error(error);
    favoriteStations = [];
  }

  renderCounts();
  renderFavorites();
}

async function addFavorite() {
  const stationName = favoriteStationSelect.value;

  if (!stationName) {
    showFavoriteNotice("추가할 역을 선택해 주세요.", "error");
    return;
  }

  const button = document.getElementById("addFavoriteBtn");
  button.disabled = true;
  button.textContent = "추가 중...";

  try {
    const response = await fetch("/favorites", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        station_name: stationName,
      }),
    });

    if (!response.ok) {
      let message = "관심 역 등록에 실패했습니다.";

      try {
        const errorData = await response.json();
        message = errorData.detail || message;
      } catch (_) {}

      throw new Error(message);
    }

    favoriteStationSelect.value = "";
    showFavoriteNotice("관심 역이 등록되었습니다.", "success");
    await loadFavorites();
  } catch (error) {
    showFavoriteNotice(error.message, "error");
  } finally {
    button.disabled = false;
    button.textContent = "추가";
  }
}

async function deleteFavorite(favoriteId) {
  if (!confirm("관심 역을 삭제할까요?")) return;

  try {
    const response = await fetch(`/favorites/${favoriteId}`, {
      method: "DELETE",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      let message = "관심 역 삭제에 실패했습니다.";

      try {
        const errorData = await response.json();
        message = errorData.detail || message;
      } catch (_) {}

      throw new Error(message);
    }

    showFavoriteNotice("관심 역이 삭제되었습니다.", "success");
    await loadFavorites();
  } catch (error) {
    showFavoriteNotice(error.message, "error");
  }
}

document
  .getElementById("addFavoriteBtn")
  .addEventListener("click", addFavorite);

function formatSuggestionDate(value) {
  if (!value) return "-";

  const parsed = new Date(value);

  if (Number.isNaN(parsed.getTime())) {
    return String(value).slice(0, 10);
  }

  return parsed.toLocaleDateString("ko-KR");
}

function getSuggestionStatusClass(status = "") {
  const normalized = String(status).replaceAll(" ", "").toLowerCase();

  if (
    normalized === "completed" ||
    normalized === "완료" ||
    normalized === "답변완료" ||
    normalized === "처리완료"
  ) {
    return "suggestion-status-completed";
  }

  if (
    normalized === "reviewing" ||
    normalized === "검토중" ||
    normalized === "처리중"
  ) {
    return "suggestion-status-reviewing";
  }

  // "처리전"(등록 직후 기본 상태)을 포함해 그 외 모든 값은 접수 상태로 처리
  return "suggestion-status-received";
}

function getSuggestionStatusText(status = "") {
  const normalized = String(status).replaceAll(" ", "").toLowerCase();

  if (
    normalized === "completed" ||
    normalized === "완료" ||
    normalized === "답변완료" ||
    normalized === "처리완료"
  ) {
    return "처리완료";
  }

  if (
    normalized === "reviewing" ||
    normalized === "검토중" ||
    normalized === "처리중"
  ) {
    return "처리중";
  }

  // "처리전" 등 관리자가 아직 확인하지 않은 상태
  return "처리전";
}

function renderMySuggestions() {
  const container = document.getElementById("mySuggestionContainer");

  if (!container) return;

  if (!mySuggestions.length) {
    container.innerHTML = `
      <div class="empty-box suggestion-empty">
        <i class="bi bi-chat-square-text"></i>
        <strong>등록한 건의사항이 없습니다.</strong>
        <p class="mb-0 mt-2">
          아래 입력창에서 서비스 개선 의견을 남겨 주세요.
        </p>
      </div>
    `;
    return;
  }

  // API가 최신순을 보장하지 않아도 최신 등록 건의가 먼저 보이도록 정렬
  const sortedSuggestions = [...mySuggestions].sort((a, b) => {
    const aDate = new Date(
      a.created_at || a.createdAt || a.registered_at || 0
    ).getTime();

    const bDate = new Date(
      b.created_at || b.createdAt || b.registered_at || 0
    ).getTime();

    return bDate - aDate;
  });

  // 마이페이지에는 최신 1건만 표시
  const suggestion = sortedSuggestions[0];

  const content =
    suggestion.content ||
    suggestion.message ||
    suggestion.suggestion_content ||
    "-";

  const station =
    suggestion.station_name ||
    suggestion.station ||
    "전체 서비스";

  const relatedTime =
    suggestion.suggestion_time ||
    suggestion.related_time ||
    "-";

  const status =
    suggestion.status ||
    suggestion.processing_status ||
    "처리전";

  const createdAt =
    suggestion.created_at ||
    suggestion.createdAt ||
    suggestion.registered_at ||
    suggestion.created_date ||
    "-";

  container.innerHTML = `
    <article class="my-suggestion-item">
      <div class="my-suggestion-main">
        <div class="my-suggestion-top">
          <span class="my-suggestion-station">${station}</span>
          <span class="suggestion-status ${getSuggestionStatusClass(status)}">
            ${getSuggestionStatusText(status)}
          </span>
        </div>

        <strong class="my-suggestion-title">
          ${content.length > 45 ? `${content.slice(0, 45)}...` : content}
        </strong>

        <p class="my-suggestion-content">${content}</p>
      </div>

      <div class="my-suggestion-meta">
        <span>
          <i class="bi bi-clock"></i>
          ${relatedTime}
        </span>
        <span>
          <i class="bi bi-calendar3"></i>
          ${formatSuggestionDate(createdAt)}
        </span>
      </div>
    </article>
  `;
}

async function loadMySuggestions() {
  try {
    const response = await fetch("/suggestions/me", {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (!response.ok) {
      let message = "건의사항을 불러오지 못했습니다.";

      try {
        const errorData = await response.json();
        message = errorData.detail || message;
      } catch (_) {}

      throw new Error(message);
    }

    mySuggestions = await response.json();
    renderCounts();
    renderMySuggestions();

  } catch (error) {
    console.error(error);
    mySuggestions = [];
    renderCounts();
    renderMySuggestions();
  }
}

function showNotice(message, type) {
  const notice = document.getElementById("suggestionNotice");
  notice.textContent = message;
  notice.className = `notice show ${type}`;
}

document
  .getElementById("suggestionForm")
  .addEventListener("submit", async event => {
    event.preventDefault();

    const content = document
      .getElementById("suggestionContent")
      .value
      .trim();

    const station = document
      .getElementById("suggestionStation")
      .value;

    const suggestionTime = document
      .getElementById("suggestionTime")
      .value
      .trim();

    const token = localStorage.getItem("access_token");

    if (!token) {
      alert("로그인이 필요합니다.");
      location.href = "/static/login.html";
      return;
    }

    if (!station) {
      showNotice("건의할 역을 선택해 주세요.", "error");
      return;
    }

    if (!content) {
      showNotice("건의 내용을 입력해 주세요.", "error");
      return;
    }

    const submitButton = event.target.querySelector(
      ".suggestion-submit"
    );

    submitButton.disabled = true;
    submitButton.textContent = "등록 중...";

    try {
      const response = await fetch("/suggestions", {
        method: "POST",

        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },

        body: JSON.stringify({
          station_name: station,
          suggestion_time: suggestionTime || null,
          content: content,
        }),
      });

      if (!response.ok) {
        let message = "건의사항 등록에 실패했습니다.";

        try {
          const errorData = await response.json();
          message = errorData.detail || message;
        } catch (_) {
          // JSON 응답이 아닐 경우 기본 메시지 사용
        }

        throw new Error(message);
      }

      await response.json();

    event.target.reset();

    showNotice(
      "건의사항이 관리자에게 등록되었습니다.",
      "success"
    );

    // DB에서 다시 조회해서 개수 갱신
    await loadMySuggestions();

    } catch (error) {
      showNotice(error.message, "error");

    } finally {
      submitButton.disabled = false;
      submitButton.textContent = "등록하기";
    }
  });

document.getElementById("clearHistoryBtn").addEventListener("click", () => {
  if (!getJson("prediction_history").length) return;
  if (!confirm("저장된 예측 기록을 모두 삭제할까요?")) return;
  setJson("prediction_history", []);
  renderAll();
});

document.getElementById("logoutAction").addEventListener("click", () => {
  ["access_token", "user_name", "user_email", "user_role"].forEach(key =>
    localStorage.removeItem(key)
  );
  location.href = "/";
});

function renderAll() {
  renderCounts();
  renderHistory();
  renderFavorites();
  renderMySuggestions();
}
renderAll();
loadFavorites();
loadMySuggestions();
