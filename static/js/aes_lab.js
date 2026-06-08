(() => {
  const form = document.querySelector("#aesForm");
  const plaintextInput = document.querySelector("#aesPlaintext");
  const alertBox = document.querySelector("#aesAlert");
  const flowView = document.querySelector("#aesFlowView");
  const technicalPanel = document.querySelector("#aesTechnicalPanel");
  const resultText = document.querySelector("#aesResultText");
  const copyResult = document.querySelector("#copyAesResult");
  const decryptForm = document.querySelector("#aesDecryptForm");
  const decryptBase64 = document.querySelector("#aesDecryptBase64");
  const decryptKey = document.querySelector("#aesDecryptKey");
  const decryptIv = document.querySelector("#aesDecryptIv");
  const plainResult = document.querySelector("#aesPlainResult");
  const decryptFlow = document.querySelector("#aesDecryptFlow");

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

  function renderTechnical(technical) {
    technicalPanel.innerHTML = "";
    technical.forEach((item) => {
      const row = document.createElement("div");
      row.className = "technical-row";
      appendText(row, "div", "technical-label", item.label);
      appendText(row, "div", "technical-value", item.value);
      technicalPanel.appendChild(row);
    });
  }

  function fillDecryptInputs(lesson) {
    decryptBase64.value = lesson.base64_result;
    decryptKey.value = lesson.key_base64;
    decryptIv.value = lesson.iv;
  }

  async function runEncrypt() {
    setAlert("");
    plainResult.textContent = "Pendiente";
    decryptFlow.innerHTML = "";

    const response = await fetch("/api/aes/encrypt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ plaintext: plaintextInput.value }),
    });
    const data = await response.json();

    if (!data.success) {
      setAlert(data.error || "No se pudo cifrar AES.");
      return;
    }

    resultText.textContent = data.lesson.base64_result;
    renderFlow(flowView, data.lesson.flow);
    renderTechnical(data.lesson.technical);
    fillDecryptInputs(data.lesson);
  }

  async function runDecrypt() {
    setAlert("");
    const response = await fetch("/api/aes/decrypt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        base64_result: decryptBase64.value,
        key: decryptKey.value,
        iv: decryptIv.value,
      }),
    });
    const data = await response.json();

    if (!data.success) {
      setAlert(data.error || "No se pudo descifrar AES.");
      return;
    }

    plainResult.textContent = data.plaintext;
    renderFlow(decryptFlow, data.lesson.flow);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    runEncrypt();
  });

  decryptForm.addEventListener("submit", (event) => {
    event.preventDefault();
    runDecrypt();
  });

  copyResult.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(resultText.textContent.trim());
    } catch {
      setAlert("No se pudo copiar el resultado Base64.");
    }
  });

  runEncrypt();
})();
