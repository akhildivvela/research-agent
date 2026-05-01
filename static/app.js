const form = document.getElementById("research-form");
const topicInput = document.getElementById("topic");
const submitButton = document.getElementById("submit-button");
const status = document.getElementById("status");
const resultCard = document.getElementById("result-card");
const resultOutput = document.getElementById("result-output");
const copyButton = document.getElementById("copy-button");

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const topic = topicInput.value.trim();
  if (!topic) {
    status.textContent = "Please enter a topic before starting.";
    resultCard.classList.add("hidden");
    return;
  }

  submitButton.disabled = true;
  status.textContent = "Research run in progress. This can take a little while.";
  resultCard.classList.add("hidden");

  try {
    const response = await fetch("/api/research", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ topic }),
    });

    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || payload.details || "Request failed.");
    }

    resultOutput.textContent = payload.report;
    resultCard.classList.remove("hidden");
    status.textContent = "Report generated successfully.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    submitButton.disabled = false;
  }
});

copyButton.addEventListener("click", async () => {
  const text = resultOutput.textContent;
  if (!text) {
    return;
  }

  try {
    await navigator.clipboard.writeText(text);
    status.textContent = "Markdown copied to your clipboard.";
  } catch (error) {
    status.textContent = "Copy failed. You can still select the text manually.";
  }
});
