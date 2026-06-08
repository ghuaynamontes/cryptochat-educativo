(() => {
  const form = document.querySelector("#historyFilters");
  const algorithm = document.querySelector("#historyAlgorithm");
  const limit = document.querySelector("#historyLimit");
  const rows = document.querySelector("#historyRows");
  const empty = document.querySelector("#historyEmpty");
  const error = document.querySelector("#historyError");
  const count = document.querySelector("#historyCount");

  function setError(message) {
    if (!message) {
      error.classList.add("d-none");
      error.textContent = "";
      return;
    }
    error.textContent = message;
    error.classList.remove("d-none");
  }

  function appendText(parent, tag, className, text) {
    const element = document.createElement(tag);
    if (className) {
      element.className = className;
    }
    element.textContent = text;
    parent.appendChild(element);
    return element;
  }

  function renderHistory(items) {
    rows.innerHTML = "";
    count.textContent = items.length;
    empty.classList.toggle("d-none", items.length !== 0);

    items.forEach((item) => {
      const row = document.createElement("tr");
      appendText(row, "td", "", new Date(item.created_at).toLocaleString());
      appendText(row, "td", "", item.algorithm);
      appendText(row, "td", "", item.sender);
      appendText(row, "td", "", item.recipient);
      appendText(row, "td", "cipher-cell", item.ciphertext);
      rows.appendChild(row);
    });
  }

  async function loadHistory() {
    setError("");
    const params = new URLSearchParams();
    if (algorithm.value) {
      params.set("algorithm", algorithm.value);
    }
    params.set("limit", limit.value || "50");

    const response = await fetch(`/api/history?${params.toString()}`);
    const data = await response.json();

    if (!data.success) {
      renderHistory([]);
      setError(data.error || "No se pudo consultar el historial.");
      return;
    }

    renderHistory(data.history);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    loadHistory();
  });

  loadHistory();
})();
