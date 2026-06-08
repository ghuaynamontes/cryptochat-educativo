const socketStatus = document.querySelector("#socketStatus");
const streams = {
  A: document.querySelector("#messagesA"),
  B: document.querySelector("#messagesB"),
};
const hackerStream = document.querySelector("#hackerMessages");

const socket = io();

function appendText(parent, tag, className, text) {
  const element = document.createElement(tag);
  if (className) {
    element.className = className;
  }
  element.textContent = text;
  parent.appendChild(element);
  return element;
}

function selectedAlgorithm(sender) {
  const checked = document.querySelector(`input[name="algorithm-${sender}"]:checked`);
  return checked ? checked.value : "vigenere";
}

function enforceSingleAlgorithm(groupName) {
  const controls = document.querySelectorAll(`input[name="${groupName}"]`);
  controls.forEach((control) => {
    control.addEventListener("change", () => {
      if (control.checked) {
        controls.forEach((item) => {
          if (item !== control) {
            item.checked = false;
          }
        });
        return;
      }

      const anyChecked = Array.from(controls).some((item) => item.checked);
      if (!anyChecked) {
        control.checked = true;
      }
    });
  });
}

function buildMessageCard(payload, viewer) {
  const item = document.createElement("div");
  const direction = payload.sender === viewer ? "outgoing" : "incoming";
  item.className = `message-item ${direction}`;

  const meta = document.createElement("div");
  meta.className = "message-meta";
  appendText(meta, "span", "", `${payload.sender_label} → ${payload.recipient_label}`);
  appendText(meta, "span", "", payload.time);
  appendText(meta, "span", "", payload.algorithm_label);
  item.appendChild(meta);

  const original = document.createElement("div");
  original.className = "message-field";
  appendText(original, "div", "message-label", "Texto Original");
  appendText(original, "div", "message-value", payload.original_text);
  item.appendChild(original);

  const encrypted = document.createElement("div");
  encrypted.className = "message-field";
  appendText(encrypted, "div", "message-label", "Texto Cifrado");
  appendText(encrypted, "div", "message-value", payload.encrypted_text);
  item.appendChild(encrypted);

  return item;
}

function buildHackerCard(payload) {
  const item = document.createElement("div");
  item.className = "message-item hacker-message";

  const encrypted = document.createElement("div");
  encrypted.className = "message-field";
  appendText(encrypted, "div", "message-label", "Ciphertext");
  appendText(encrypted, "div", "message-value", payload.ciphertext);
  item.appendChild(encrypted);

  return item;
}

function addSystemMessage(message) {
  Object.values(streams).forEach((stream) => {
    const item = document.createElement("div");
    item.className = "message-item";
    appendText(item, "div", "message-meta", "Sistema");
    appendText(item, "div", "message-value", message);
    stream.prepend(item);
  });
}

function addErrorMessage(sender, message) {
  const stream = streams[sender] || streams.A;
  const item = document.createElement("div");
  item.className = "message-item incoming";
  appendText(item, "div", "message-meta", "Error");
  appendText(item, "div", "message-value", message);
  stream.prepend(item);
}

socket.on("connect", () => {
  socketStatus.textContent = "Conectado";
});

socket.on("disconnect", () => {
  socketStatus.textContent = "Desconectado";
});

socket.on("system", (payload) => {
  addSystemMessage(payload.message);
});

socket.on("chat_message", (payload) => {
  Object.entries(streams).forEach(([viewer, stream]) => {
    stream.prepend(buildMessageCard(payload, viewer));
  });
});

socket.on("hacker_intercept", (payload) => {
  hackerStream.prepend(buildHackerCard(payload));
});

socket.on("chat_error", (payload) => {
  addErrorMessage(payload.sender, payload.error);
});

document.querySelectorAll(".chat-form").forEach((form) => {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const sender = form.dataset.sender;
    const textarea = form.querySelector("textarea");
    socket.emit("send_chat_message", {
      sender,
      text: textarea.value,
      algorithm: selectedAlgorithm(sender),
      vigenere_key: "TCPIP",
    });
  });
});

enforceSingleAlgorithm("algorithm-A");
enforceSingleAlgorithm("algorithm-B");
