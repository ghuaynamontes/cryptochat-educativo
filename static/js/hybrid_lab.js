(() => {
  const form = document.querySelector("#hybridForm");
  const messageInput = document.querySelector("#hybridMessage");
  const alertBox = document.querySelector("#hybridAlert");
  const messageFlow = document.querySelector("#hybridMessageFlow");
  const keyFlow = document.querySelector("#hybridKeyFlow");
  const receiveFlow = document.querySelector("#hybridReceiveFlow");
  const transmissionPanel = document.querySelector("#hybridTransmission");
  const technicalPanel = document.querySelector("#hybridTechnicalPanel");
  const explanationsPanel = document.querySelector("#hybridExplanations");

  if (!form) {
    return;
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

  function renderFlow(container, flow) {
    container.innerHTML = "";
    flow.forEach((item, index) => {
      const row = document.createElement("div");
      row.className = "flow-row";
      appendText(row, "div", "flow-label", item.label);
      appendText(row, "div", "flow-token", item.value);
      container.appendChild(row);

      if (index < flow.length - 1) {
        appendText(container, "div", "flow-arrow", "↓");
      }
    });
  }

  function renderTechnical(container, items) {
    container.innerHTML = "";
    items.forEach((item) => {
      const row = document.createElement("div");
      row.className = "technical-row";
      appendText(row, "div", "technical-label", item.label);
      appendText(row, "div", "technical-value", item.value);
      container.appendChild(row);
    });
  }

  function renderExplanations(items) {
    explanationsPanel.innerHTML = "";
    items.forEach((item) => {
      const block = document.createElement("div");
      block.className = "explanation-item";
      appendText(block, "div", "explanation-title", item.label);
      appendText(block, "div", "explanation-body", item.value);
      explanationsPanel.appendChild(block);
    });
  }

  async function runHybrid() {
    setAlert("");
    const response = await fetch("/api/hybrid/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: messageInput.value }),
    });
    const data = await response.json();

    if (!data.success) {
      setAlert(data.error || "No se pudo ejecutar la simulacion hibrida.");
      return;
    }

    renderFlow(messageFlow, data.lesson.message_flow);
    renderFlow(keyFlow, data.lesson.key_flow);
    renderFlow(receiveFlow, data.lesson.receive_flow);
    renderTechnical(transmissionPanel, data.lesson.transmission);
    renderTechnical(technicalPanel, data.lesson.technical);
    renderExplanations(data.lesson.explanations);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    runHybrid();
  });

  runHybrid();
})();
