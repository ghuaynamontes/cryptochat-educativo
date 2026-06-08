(() => {
  const buttons = document.querySelectorAll("[data-lab]");
  const modules = document.querySelectorAll(".lab-module");

  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const target = button.dataset.lab;
      buttons.forEach((item) => item.classList.toggle("active", item === button));
      modules.forEach((module) => {
        module.classList.toggle("active", module.id === `${target}Lab`);
      });
    });
  });
})();
