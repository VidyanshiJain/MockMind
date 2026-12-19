const notesInput = document.getElementById("notesInput");
const extractBtn = document.getElementById("extractBtn");
const statusText = document.getElementById("statusText");
const notesDisplay = document.getElementById("notesDisplay");
const modeCards = document.querySelectorAll(".mode-card");

let selectedMode = "exact";

// Mode switch logic with try-catch
modeCards.forEach((card) => {
  card.addEventListener("click", () => {
    try {
      modeCards.forEach((c) => c.classList.remove("active"));
      card.classList.add("active");
      selectedMode = card.getAttribute("data-mode") || "exact";
    } catch (err) {
      console.error("Mode select error:", err);
    }
  });
});

// Generate Output button logic with full error handling
extractBtn.addEventListener("click", async () => {
  try {
    const files = notesInput.files;

    if (!files || files.length === 0) {
      statusText.textContent = "Pehle kam se kam ek photo ya PDF select karein.";
      return;
    }

    const startTime = Date.now();
    extractBtn.disabled = true;

    statusText.textContent =
      selectedMode === "exact"
        ? "Notes aur diagram extract ho rahe hain..."
        : "Efficient notes aur mindmap ban raha hai...";

    notesDisplay.innerHTML =
      '<div class="loading">Processing... thoda wait karein.</div>';

    const formData = new FormData();
    for (const file of files) {
      formData.append("files", file);
    }
    formData.append("mode", selectedMode);

    const response = await fetch("http://127.0.0.1:8000/extract-notes", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Server ne HTTP ${response.status} error bheja.`);
    }

    const data = await response.json();

    if (data.status === "error") {
      notesDisplay.innerHTML =
        data.content_html ||
        '<div class="error-state">Backend mein error aaya.</div>';
      statusText.textContent = "Backend error aaya — niche message check karein.";
      return;
    }

    notesDisplay.innerHTML = data.content_html;

    // SVG diagrams ko non-editable banayein taaki text edit karte waqt diagram kharab na ho
    try {
      const svgs = notesDisplay.querySelectorAll("svg");
      svgs.forEach((svg) => svg.setAttribute("contenteditable", "false"));
    } catch (svgErr) {
      console.error("SVG lock error:", svgErr);
    }

    const totalSec = ((Date.now() - startTime) / 1000).toFixed(1);
    statusText.textContent = `Done (${totalSec}s)! Aap niche text par directly click karke edit kar sakte hain.`;
  } catch (error) {
    console.error("Frontend fetch/render error:", error);
    statusText.textContent =
      "Error aaya — check karein ki Python server chal raha hai ya nahi.";
    notesDisplay.innerHTML = `<div class="error-state">Failed to process notes: ${error.message}</div>`;
  } finally {
    extractBtn.disabled = false;
  }
});
