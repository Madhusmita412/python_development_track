function showToast(message, type) {
  const existing = document.querySelector(".toast");
  if (existing) existing.remove();
  const toast = document.createElement("div");
  toast.className = "toast" + (type ? " " + type : "");
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3500);
}

async function apiRequest(url, options) {
  options = options || {};
  options.headers = Object.assign({ "Content-Type": "application/json" }, options.headers || {});
  const response = await fetch(url, options);
  let data = null;
  try {
    data = await response.json();
  } catch (err) {
    data = null;
  }
  if (!response.ok) {
    const message = (data && data.error) || "Request failed.";
    throw new Error(message);
  }
  return data;
}

async function apiGet(url) {
  return apiRequest(url, { method: "GET" });
}

async function apiPost(url, body) {
  return apiRequest(url, { method: "POST", body: JSON.stringify(body || {}) });
}

async function apiDelete(url) {
  return apiRequest(url, { method: "DELETE" });
}

function formCollect(form) {
  const data = {};
  new FormData(form).forEach((value, key) => {
    data[key] = value;
  });
  return data;
}
