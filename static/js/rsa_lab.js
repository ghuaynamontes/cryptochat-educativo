(() => {
  const form = document.querySelector("#rsaForm");
  const plaintextInput = document.querySelector("#rsaPlaintext");
  const alertBox = document.querySelector("#rsaAlert");
  const keyStatus = document.querySelector("#rsaKeyStatus");
  const generateKeysButton = document.querySelector("#generateRsaKeys");
  const flowView = document.querySelector("#rsaFlowView");
  const ciphertextView = document.querySelector("#rsaCiphertext");
  const technicalPanel = document.querySelector("#rsaTechnicalPanel");
  const publicKeyPem = document.querySelector("#rsaPublicKeyPem");
  const privateKeyPem = document.querySelector("#rsaPrivateKeyPem");
  const copyCiphertext = document.querySelector("#copyRsaCiphertext");

  if (!form) {
    return;
  }

  let keyId = "";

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

  async function generateKeys() {
    setAlert("");
    keyStatus.textContent = "Generando...";
    const response = await fetch("/api/rsa/keypair", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ bits: 2048 }),
    });
    const data = await response.json();

    if (!data.success) {
      keyStatus.textContent = "Pendiente";
      setAlert(data.error || "No se pudieron generar las llaves RSA.");
      return false;
    }

    keyId = data.key_id;
    keyStatus.textContent = `key_id ${keyId.slice(0, 8)}...`;
    publicKeyPem.textContent = data.lesson.public_key_pem;
    privateKeyPem.textContent = data.lesson.private_key_pem;
    return true;
  }

  async function runRoundTrip() {
    setAlert("");
    if (!keyId) {
      const generated = await generateKeys();
      if (!generated) {
        return;
      }
    }

    const response = await fetch("/api/rsa/round-trip", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        plaintext: plaintextInput.value,
        key_id: keyId,
      }),
    });
    const data = await response.json();

    if (!data.success) {
      setAlert(data.error || "No se pudo ejecutar RSA.");
      return;
    }

    ciphertextView.textContent = data.ciphertext;
    renderFlow(data.lesson.flow);
    renderTechnical(data.lesson.encrypt.technical);
  }

  generateKeysButton.addEventListener("click", async () => {
    const generated = await generateKeys();
    if (generated) {
      runRoundTrip();
    }
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    runRoundTrip();
  });

  copyCiphertext.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(ciphertextView.textContent.trim());
    } catch {
      setAlert("No se pudo copiar el ciphertext.");
    }
  });

  generateKeys().then((generated) => {
    if (generated) {
      runRoundTrip();
    }
  });
})();
