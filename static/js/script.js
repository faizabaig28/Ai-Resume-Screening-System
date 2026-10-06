document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
      const fieldId = button.getAttribute("data-password-toggle");
      const field = document.getElementById(fieldId);
      if (!field) return;

      const isHidden = field.type === "password";
      field.type = isHidden ? "text" : "password";
      button.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
      button.setAttribute("title", isHidden ? "Hide password" : "Show password");
    });
  });

  const fileInput = document.querySelector("[data-resume-input]");
  const fileName = document.querySelector("[data-file-name]");
  const dropzone = document.querySelector("[data-dropzone]");

  if (fileInput && fileName) {
    fileInput.addEventListener("change", () => {
      fileName.textContent = fileInput.files?.[0]?.name || "No file selected";
    });
  }

  if (dropzone && fileInput) {
    ["dragenter", "dragover"].forEach((eventName) => {
      dropzone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropzone.classList.add("dragover");
      });
    });

    ["dragleave", "drop"].forEach((eventName) => {
      dropzone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropzone.classList.remove("dragover");
      });
    });

    dropzone.addEventListener("drop", (event) => {
      const files = event.dataTransfer.files;
      if (!files.length) return;
      fileInput.files = files;
      if (fileName) fileName.textContent = files[0].name;
    });
  }
});
