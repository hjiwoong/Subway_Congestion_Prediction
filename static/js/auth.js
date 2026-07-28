function showError(id, message) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = message;
  el.classList.remove("d-none");
}

function clearError(id) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = "";
  el.classList.add("d-none");
}

async function readError(response) {
  try {
    const data = await response.json();
    if (Array.isArray(data.detail)) {
      return data.detail.map(item => item.msg).join(", ");
    }
    return data.detail || data.message || `요청에 실패했습니다. (${response.status})`;
  } catch {
    return `요청에 실패했습니다. (${response.status})`;
  }
}

function decodeJwtPayload(token) {
  try {
    const part = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    const decoded = decodeURIComponent(
      atob(part)
        .split("")
        .map(char => "%" + ("00" + char.charCodeAt(0).toString(16)).slice(-2))
        .join("")
    );
    return JSON.parse(decoded);
  } catch {
    return {};
  }
}

document.querySelectorAll(".password-toggle").forEach(button => {
  button.addEventListener("click", () => {
    const input = document.getElementById(button.dataset.target);
    if (!input) return;

    input.type = input.type === "password" ? "text" : "password";
    button.innerHTML = `<i class="bi ${
      input.type === "password" ? "bi-eye" : "bi-eye-slash"
    }"></i>`;
  });
});

const loginForm = document.getElementById("loginForm");

loginForm?.addEventListener("submit", async event => {
  event.preventDefault();
  clearError("loginError");

  const email = document.getElementById("loginEmail").value.trim();
  const password = document.getElementById("loginPw").value;
  const button = document.getElementById("loginSubmitBtn");

  if (!email || !password) {
    showError("loginError", "이메일과 비밀번호를 모두 입력해 주세요.");
    return;
  }

  button.disabled = true;
  button.innerHTML =
    '<span class="spinner-border spinner-border-sm"></span> 로그인 중...';

  try {
    const response = await fetch("/users/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({email, password}),
    });

    if (!response.ok) {
      throw new Error(await readError(response));
    }

    const data = await response.json();
    const payload = decodeJwtPayload(data.access_token);

    localStorage.setItem("access_token", data.access_token);
    localStorage.setItem("user_role", payload.role || data.role || "user");
    localStorage.setItem("user_name", data.name || email.split("@")[0]);
    localStorage.setItem("user_email", data.email || email);

    location.href =
      (payload.role || data.role) === "admin" ? "/admin" : "/mypage";
  } catch (error) {
    showError("loginError", error.message);
  } finally {
    button.disabled = false;
    button.innerHTML = "<span>로그인</span><i class='bi bi-arrow-right'></i>";
  }
});

const passwordInput = document.getElementById("signupPw");

passwordInput?.addEventListener("input", () => {
  const value = passwordInput.value;

  const checks = {
    length: value.length >= 8,
    uppercase: /[A-Z]/.test(value),
    lowercase: /[a-z]/.test(value),
    number: /\d/.test(value),
    special: /[^A-Za-z0-9]/.test(value),
  };

  Object.entries(checks).forEach(([rule, isValid]) => {
    const element = document.querySelector(`[data-rule="${rule}"]`);
    if (!element) return;

    element.classList.toggle("ok", isValid);
    element.querySelector("i").className =
      `bi ${isValid ? "bi-check-circle-fill" : "bi-circle"}`;
  });
});

const signupForm = document.getElementById("signupForm");

signupForm?.addEventListener("submit", async event => {
  event.preventDefault();
  clearError("signupError");

  const name = document.getElementById("signupName").value.trim();
  const email = document.getElementById("signupEmail").value.trim();
  const password = document.getElementById("signupPw").value;
  const confirmPassword = document.getElementById("signupPwConfirm").value;
  const button = document.getElementById("signupSubmitBtn");

  if (!name || !email || !password || !confirmPassword) {
    showError("signupError", "모든 항목을 입력해 주세요.");
    return;
  }

  if (password !== confirmPassword) {
    showError("signupError", "비밀번호가 서로 일치하지 않습니다.");
    return;
  }

  const validPassword =
    password.length >= 8 &&
    /[A-Z]/.test(password) &&
    /[a-z]/.test(password) &&
    /\d/.test(password) &&
    /[^A-Za-z0-9]/.test(password);

  if (!validPassword) {
    showError(
      "signupError",
      "비밀번호는 8자 이상이며 대문자·소문자·숫자·특수문자를 모두 포함해야 합니다."
    );
    return;
  }

  button.disabled = true;
  button.innerHTML =
    '<span class="spinner-border spinner-border-sm"></span> 가입 중...';

  try {
    const response = await fetch("/users/signup", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({name, email, password}),
    });

    if (!response.ok) {
      throw new Error(await readError(response));
    }

    alert("회원가입이 완료되었습니다. 로그인해 주세요.");
    location.href = "/static/login.html";
  } catch (error) {
    showError("signupError", error.message);
  } finally {
    button.disabled = false;
    button.innerHTML =
      "<span>회원가입 완료</span><i class='bi bi-arrow-right'></i>";
  }
});
