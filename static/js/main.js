document.addEventListener("DOMContentLoaded", () => {
  const btn = document.getElementById("generate-btn");
  if (!btn) return;

  const box = document.getElementById("ai-summary-box");
  const errorBox = document.getElementById("ai-error");

  btn.addEventListener("click", async () => {
    const studentId = btn.dataset.studentId;
    const originalLabel = btn.textContent;

    btn.disabled = true;
    btn.textContent = "Generating...";
    errorBox.style.display = "none";

    try {
      const resp = await fetch(`/students/${studentId}/generate-summary`, {
        method: "POST",
      });
      const data = await resp.json();

      if (data.ok) {
        box.innerHTML = `<pre class="ai-text"></pre>`;
        box.querySelector(".ai-text").textContent = data.summary;
        btn.textContent = "Regenerate with Gemini";
      } else {
        errorBox.textContent = data.error || "Something went wrong generating the summary.";
        errorBox.style.display = "block";
        btn.textContent = originalLabel;
      }
    } catch (err) {
      errorBox.textContent = "Network error while contacting the server.";
      errorBox.style.display = "block";
      btn.textContent = originalLabel;
    } finally {
      btn.disabled = false;
    }
  });
});
