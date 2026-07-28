(() => {
  const token = localStorage.getItem("access_token");
  const role = localStorage.getItem("user_role");
  const userName = localStorage.getItem("user_name");

  const header = document.querySelector("#siteHeader");
  if (header) {
    header.className = "site-header";
    header.innerHTML = `
      <div class="container inner">
        <a href="/" class="brand"><span class="brand-mark">2</span><span>혼잡도 예측</span></a>
        <nav class="site-nav">
          <a href="/">홈</a>
          <a href="/predict">혼잡도 예측</a>
          ${
            token
              ? role === "admin"
                ? '<a href="/admin">관리자</a>'
                : '<a href="/mypage">마이페이지</a>'
              : ""
          }
        </nav>
        <div class="header-actions">
          ${token
            ? `<span class="hide-mobile">${userName || "회원"}님</span><button type="button" id="logoutBtn">로그아웃</button>`
            : `<a class="hide-mobile" href="/static/login.html">로그인</a><a class="primary" href="/static/signup.html">회원가입</a>`}
          <button class="mobile-toggle" id="mobileToggle" aria-label="메뉴"><i class="bi bi-list"></i></button>
        </div>
      </div>`;
    document.querySelector("#mobileToggle")?.addEventListener("click", () => header.classList.toggle("open"));
    document.querySelector("#logoutBtn")?.addEventListener("click", () => {
      ["access_token", "user_role", "user_name"].forEach(k => localStorage.removeItem(k));
      location.href = "/";
    });
  }

  const footer = document.querySelector("#siteFooter");
  if (footer) {
    footer.className = "site-footer";
    footer.innerHTML = `
      <div class="container inner">
        <div><strong>서울 지하철 2호선 혼잡도 예측</strong><p>데이터 기반 머신러닝 프로젝트</p></div>
        <div class="footer-links"><a href="/">홈</a><a href="/predict">예측하기</a><a href="/docs">API 문서</a></div>
      </div>`;
  }
})();