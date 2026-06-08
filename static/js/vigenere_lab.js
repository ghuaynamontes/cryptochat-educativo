(() => {
  const form = document.querySelector("#vigenereForm");
  const textInput = document.querySelector("#textInput");
  const keyInput = document.querySelector("#keyInput");
  const resultText = document.querySelector("#resultText");
  const stepsBody = document.querySelector("#stepsBody");
  const flowView = document.querySelector("#flowView");
  const alertBox = document.querySelector("#alertBox");
  const copyResult = document.querySelector("#copyResult");

  if (!form) {
    return;
  }

  function activeMode() {
    return document.querySelector('input[name="mode"]:checked').value;
  }

  function endpointFor(mode) {
    return mode === "decrypt" ? "/api/vigenere/decrypt" : "/api/vigenere/encrypt";
  }

  function setAlert(message) {
    if (!message) {
      alertBox.classList.add("d-none");
      alertBox.textContent = "";
      return;
    }

    alertBox.textContent = message;
    alertBox.classList.remove("d-none");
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

  function renderFlow(flow) {
    flowView.innerHTML = "";
    flow.forEach((item, index) => {
      const row = document.createElement("div");
      row.className = "flow-row";
      appendText(row, "div", "flow-label", item.label);
      appendText(row, "div", "flow-token", item.value);
      flowView.appendChild(row);

      if (index < flow.length - 1) {
        appendText(flowView, "div", "flow-arrow", "↓");
      }
    });
  }

  function renderTable(table) {
    stepsBody.innerHTML = "";
    table.forEach((step) => {
      const row = document.createElement("tr");

      appendText(row, "td", "", step.position);
      appendText(row, "td", "", `${step.text} (${step.text_value})`);
      appendText(row, "td", "", `${step.key} (${step.key_value})`);
      appendText(row, "td", "", step.operation);
      appendText(row, "td", "", `${step.result} (${step.result_value})`);

      stepsBody.appendChild(row);
    });
  }

  async function runLab() {
    setAlert("");
    const mode = activeMode();
    const response = await fetch(endpointFor(mode), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: textInput.value,
        key: keyInput.value,
      }),
    });
    const data = await response.json();

    if (!data.success) {
      setAlert(data.error || "No se pudo ejecutar el laboratorio.");
      return;
    }

    resultText.textContent = data.lesson.result;
    renderFlow(data.lesson.flow);
    renderTable(data.lesson.table);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    runLab();
  });

  document.querySelectorAll('input[name="mode"]').forEach((control) => {
    control.addEventListener("change", runLab);
  });

  copyResult.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(resultText.textContent.trim());
    } catch {
      setAlert("No se pudo copiar el resultado.");
    }
  });

  runLab();
})();
