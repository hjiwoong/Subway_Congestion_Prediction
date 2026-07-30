const TARGET_STATIONS = [
  "잠실역","홍대입구역","강남역","구로디지털단지역","신림역",
  "삼성역","성수역","선릉역","을지로입구역","신도림역"
];
const token = localStorage.getItem("access_token");
let mySuggestions = [];
let favoriteStations = [];
let predictionHistory = [];
let currentSuggestionIndex = 0;

if (!token) {
  alert("로그인이 필요한 페이지입니다.");
  location.href = "/static/login.html";
  throw new Error("로그인이 필요합니다.");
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
  document.getElementById("profileHistoryCount").textContent =
    `${predictionHistory.length}건`;
  document.getElementById("profileFavoriteCount").textContent =
    `${favoriteStations.length}개`;
  document.getElementById("profileSuggestionCount").textContent =
    `${mySuggestions.length}건`;

  document.getElementById("summaryHistory").textContent = predictionHistory.length;
  document.getElementById("summaryFavorite").textContent = favoriteStations.length;
  document.getElementById("summarySuggestion").textContent = mySuggestions.length;
}

function renderHistory() {
  const container = document.getElementById("historyContainer");

  if (!predictionHistory.length) {
    container.innerHTML = `
      <div class="empty-box">
        <i class="bi bi-clock-history"></i>
        <strong>저장된 예측 기록이 없습니다.</strong>
        <p class="mb-0 mt-2">혼잡도를 예측하면 DB 기록이 여기에 표시됩니다.</p>
      </div>`;
    return;
  }

  container.innerHTML = `<div class="history-list">${predictionHistory.slice(0, 10).map(item => `
    <article class="history-item">
      <div>
        <div class="history-station">${item.station_name || "-"}</div>
        <div class="history-meta">예상 ${Number(item.predicted_count || 0).toLocaleString("ko-KR")}명</div>
      </div>
      <div class="history-meta">${item.predict_date || "-"}</div>
      <div class="history-meta">${String(item.hour ?? "-").padStart(2, "0")}:00</div>
      <div>
        <span class="level-badge level-${normalizeLevel(item.congestion_level)}">
          ${item.congestion_level || "-"}
        </span>
      </div>
      <button class="history-delete" type="button" data-history-id="${item.id}" title="삭제">
        <i class="bi bi-trash3"></i>
      </button>
    </article>`).join("")}</div>`;

  container.querySelectorAll("[data-history-id]").forEach(button => {
    button.addEventListener("click", () => deletePredictionHistory(button.dataset.historyId));
  });
}

async function loadPredictionHistory() {
  try {
    const response = await fetch("/prediction-history/me", {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(data.detail || "예측 기록을 불러오지 못했습니다.");
    }
    predictionHistory = await response.json();
  } catch (error) {
    console.error(error);
    predictionHistory = [];
  }
  renderCounts();
  renderHistory();
}

async function deletePredictionHistory(historyId) {
  if (!confirm("이 예측 기록을 삭제할까요?")) return;
  const response = await fetch(`/prediction-history/${historyId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    alert(data.detail || "예측 기록 삭제에 실패했습니다.");
    return;
  }
  await loadPredictionHistory();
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

function escapeHtml(value = "") {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderMySuggestions() {
  const container = document.getElementById("mySuggestionContainer");
  const prevButton = document.getElementById("suggestionPrevBtn");
  const nextButton = document.getElementById("suggestionNextBtn");
  const pageText = document.getElementById("suggestionPageText");
  const dots = document.getElementById("suggestionDots");

  if (!container) return;

  if (!mySuggestions.length) {
    currentSuggestionIndex = 0;
    container.innerHTML = `
      <div class="empty-box suggestion-empty">
        <i class="bi bi-chat-square-text"></i>
        <strong>등록한 건의사항이 없습니다.</strong>
        <p class="mb-0 mt-2">아래 입력창에서 서비스 개선 의견을 남겨 주세요.</p>
      </div>`;
    if (prevButton) prevButton.disabled = true;
    if (nextButton) nextButton.disabled = true;
    if (pageText) pageText.textContent = "";
    if (dots) dots.innerHTML = "";
    return;
  }

  const sortedSuggestions = [...mySuggestions].sort((a, b) =>
    new Date(b.created_at || 0).getTime() - new Date(a.created_at || 0).getTime()
  );

  if (currentSuggestionIndex >= sortedSuggestions.length) {
    currentSuggestionIndex = sortedSuggestions.length - 1;
  }

  const suggestion = sortedSuggestions[currentSuggestionIndex];
  const content = suggestion.content || "-";
  const station = suggestion.station_name || suggestion.station || "전체 서비스";
  const relatedTime = suggestion.suggestion_time != null
    ? `${String(suggestion.suggestion_time).padStart(2, "0")}:00`
    : "-";
  const status = suggestion.status || "처리전";
  const createdAt = suggestion.created_at || "-";

  container.innerHTML = `
    <article class="my-suggestion-item">
      <div class="my-suggestion-main">
        <div class="my-suggestion-top">
          <span class="my-suggestion-station">${escapeHtml(station)}</span>
          <span class="suggestion-status ${getSuggestionStatusClass(status)}">
            ${getSuggestionStatusText(status)}
          </span>
        </div>
        <strong class="my-suggestion-title">
          ${escapeHtml(content.length > 45 ? `${content.slice(0, 45)}...` : content)}
        </strong>
        <p class="my-suggestion-content">${escapeHtml(content)}</p>
      </div>
      <div class="my-suggestion-meta">
        <span><i class="bi bi-clock"></i>${escapeHtml(relatedTime)}</span>
        <span><i class="bi bi-calendar3"></i>${formatSuggestionDate(createdAt)}</span>
      </div>
    </article>`;

  if (prevButton) prevButton.disabled = currentSuggestionIndex === 0;
  if (nextButton) nextButton.disabled = currentSuggestionIndex === sortedSuggestions.length - 1;
  if (pageText) pageText.textContent = `${currentSuggestionIndex + 1} / ${sortedSuggestions.length}`;
  if (dots) {
    dots.innerHTML = sortedSuggestions.map((_, index) => `
      <button type="button" class="suggestion-dot ${index === currentSuggestionIndex ? "active" : ""}"
        data-suggestion-index="${index}" aria-label="${index + 1}번째 건의사항"></button>`).join("");
    dots.querySelectorAll("[data-suggestion-index]").forEach(button => {
      button.addEventListener("click", () => {
        currentSuggestionIndex = Number(button.dataset.suggestionIndex);
        renderMySuggestions();
      });
    });
  }
}

const suggestionPrevBtn = document.getElementById("suggestionPrevBtn");
const suggestionNextBtn = document.getElementById("suggestionNextBtn");

suggestionPrevBtn?.addEventListener("click", () => {
  if (currentSuggestionIndex > 0) {
    currentSuggestionIndex -= 1;
    renderMySuggestions();
  }
});

suggestionNextBtn?.addEventListener("click", () => {
  if (currentSuggestionIndex < mySuggestions.length - 1) {
    currentSuggestionIndex += 1;
    renderMySuggestions();
  }
});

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
    currentSuggestionIndex = 0;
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
      .value;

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

    if (!Number.isInteger(suggestionTime) || suggestionTime < 6 || suggestionTime > 23) {
      showNotice("관련 시간을 06:00~23:00 중에서 선택해 주세요.", "error");
      return;
    }

    if (!suggestionTime) {
      showNotice("관련 시간을 선택해 주세요.", "error");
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
          suggestion_time: suggestionTime,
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

document.getElementById("clearHistoryBtn").addEventListener("click", async () => {
  if (!predictionHistory.length) return;
  if (!confirm("DB에 저장된 내 예측 기록을 모두 삭제할까요?")) return;

  const response = await fetch("/prediction-history/me/all", {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    alert(data.detail || "예측 기록 전체 삭제에 실패했습니다.");
    return;
  }

  await loadPredictionHistory();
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
loadPredictionHistory();
loadFavorites();
loadMySuggestions();
