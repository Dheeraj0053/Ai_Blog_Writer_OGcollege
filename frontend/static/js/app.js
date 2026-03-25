const keywordInput = document.getElementById("keyword");
const generateBtn = document.getElementById("generateBtn");
const statusText = document.getElementById("statusText");
const progressBar = document.getElementById("progressBar");

const emptyState = document.getElementById("emptyState");
const resultState = document.getElementById("resultState");
const errorState = document.getElementById("errorState");

const blogTitle = document.getElementById("blogTitle");
const resultMessage = document.getElementById("resultMessage");
const docxPath = document.getElementById("docxPath");
const imagePath = document.getElementById("imagePath");
const errorText = document.getElementById("errorText");

function setProgress(value, message) {
  progressBar.style.width = `${Math.max(0, Math.min(100, value))}%`;
  statusText.textContent = message;
}

function showState(type) {
  emptyState.classList.add("hidden");
  resultState.classList.add("hidden");
  errorState.classList.add("hidden");

  if (type === "empty") emptyState.classList.remove("hidden");
  if (type === "result") resultState.classList.remove("hidden");
  if (type === "error") errorState.classList.remove("hidden");
}

async function generateBlog() {
  const keyword = keywordInput.value.trim();
  if (!keyword) {
    showState("error");
    errorText.textContent = "Please enter a keyword/topic first.";
    return;
  }

  generateBtn.disabled = true;
  showState("empty");
  setProgress(10, "Validating input...");

  try {
    setProgress(25, "Generating title and analysis...");

    const response = await fetch("/generate-blog", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ keyword }),
    });

    setProgress(70, "Building DOCX and preparing downloads...");

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Unknown API error");
    }

    blogTitle.textContent = data.title || "Blog generated";
    resultMessage.textContent = "Your blog has been generated successfully.";
    docxPath.textContent = data.docx_file || "output/blog_output.docx";
    imagePath.textContent = data.image_file || "output/image.jpg";

    showState("result");
    setProgress(100, "Done. You can now download the files.");
  } catch (err) {
    showState("error");
    errorText.textContent = err.message || "Something went wrong.";
    setProgress(0, "Failed. Please review the error and retry.");
  } finally {
    generateBtn.disabled = false;
  }
}

generateBtn.addEventListener("click", generateBlog);
keywordInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    generateBlog();
  }
});
