const API_BASE = "http://localhost:8000";

const statusEl = document.getElementById("status");
const fileInput = document.getElementById("fileInput");
const originalPreview = document.getElementById("originalPreview");
const processedPreview = document.getElementById("processedPreview");
const opSelect = document.getElementById("opSelect");
const addOpBtn = document.getElementById("addOpBtn");
const pipelineList = document.getElementById("pipelineList");
const previewBtn = document.getElementById("previewBtn");
const applyBtn = document.getElementById("applyBtn");
const savedInfo = document.getElementById("savedInfo");
const placeholders = {
  originalPreview: document.querySelector('[data-for="originalPreview"]'),
  processedPreview: document.querySelector('[data-for="processedPreview"]'),
};

let imageId = null;
let pipeline = [];
let previewUrl = null;

const OP_CONFIG = {
  grayscale: {
    label: "Grayscale",
    defaults: () => ({ op: "grayscale" }),
    fields: () => [],
  },
  brightness: {
    label: "Brightness",
    defaults: () => ({ op: "brightness", factor: 1.0 }),
    fields: () => [
      { key: "factor", label: "Factor", type: "number", min: 0.1, max: 3.0, step: 0.1 },
    ],
  },
  blur: {
    label: "Blur",
    defaults: () => ({ op: "blur", radius: 2.0 }),
    fields: () => [
      { key: "radius", label: "Radius", type: "number", min: 0, max: 30, step: 0.5 },
    ],
  },
  edge_detect: {
    label: "Edge Detect",
    defaults: () => ({
      op: "edge_detect",
      method: "canny",
      low_threshold: 50,
      high_threshold: 150,
      ksize: 3,
    }),
    fields: (step) => {
      const fields = [
        {
          key: "method",
          label: "Method",
          type: "select",
          options: [
            { value: "canny", label: "Canny" },
            { value: "sobel", label: "Sobel" },
          ],
        },
      ];
      if (step.method === "canny") {
        fields.push(
          { key: "low_threshold", label: "Low", type: "number", min: 0, max: 255, step: 1 },
          { key: "high_threshold", label: "High", type: "number", min: 0, max: 255, step: 1 }
        );
      } else {
        fields.push({ key: "ksize", label: "Kernel", type: "number", min: 1, max: 31, step: 2 });
      }
      return fields;
    },
  },
  resize: {
    label: "Resize",
    defaults: () => ({ op: "resize", width: 512, height: 512 }),
    fields: () => [
      { key: "width", label: "Width", type: "number", min: 1, max: 8000, step: 1 },
      { key: "height", label: "Height", type: "number", min: 1, max: 8000, step: 1 },
    ],
  },
  rotate: {
    label: "Rotate",
    defaults: () => ({ op: "rotate", angle: 90 }),
    fields: () => [
      {
        key: "angle",
        label: "Angle",
        type: "select",
        options: [
          { value: 0, label: "0" },
          { value: 90, label: "90" },
          { value: 180, label: "180" },
          { value: 270, label: "270" },
        ],
      },
    ],
  },
  crop: {
    label: "Crop",
    defaults: () => ({ op: "crop", x: 0, y: 0, width: 100, height: 100 }),
    fields: () => [
      { key: "x", label: "X", type: "number", min: 0, step: 1 },
      { key: "y", label: "Y", type: "number", min: 0, step: 1 },
      { key: "width", label: "Width", type: "number", min: 1, step: 1 },
      { key: "height", label: "Height", type: "number", min: 1, step: 1 },
    ],
  },
};

function setStatus(message, isError = false) {
  statusEl.textContent = message;
  statusEl.style.color = isError ? "#b0431e" : "var(--accent)";
}

function revokePreviewUrl() {
  if (previewUrl) {
    URL.revokeObjectURL(previewUrl);
    previewUrl = null;
  }
}

function togglePlaceholder(targetId, hasImage) {
  const placeholder = placeholders[targetId];
  if (!placeholder) return;
  placeholder.classList.toggle("is-hidden", hasImage);
}

function renderPipeline() {
  pipelineList.innerHTML = "";

  if (pipeline.length === 0) {
    const empty = document.createElement("div");
    empty.className = "saved-info";
    empty.textContent = "No operations yet. Add one to start building.";
    pipelineList.appendChild(empty);
    return;
  }

  pipeline.forEach((step, index) => {
    const config = OP_CONFIG[step.op];
    const item = document.createElement("div");
    item.className = "pipeline-item";

    const header = document.createElement("header");
    header.textContent = `${index + 1}. ${config.label}`;

    const removeBtn = document.createElement("button");
    removeBtn.textContent = "Remove";
    removeBtn.addEventListener("click", () => {
      pipeline.splice(index, 1);
      renderPipeline();
    });
    header.appendChild(removeBtn);

    const row = document.createElement("div");
    row.className = "row";

    const fields = config.fields(step);
    fields.forEach((field) => {
      const wrapper = document.createElement("label");
      wrapper.className = "field";
      wrapper.textContent = field.label;

      let input;
      if (field.type === "select") {
        input = document.createElement("select");
        field.options.forEach((option) => {
          const opt = document.createElement("option");
          opt.value = option.value;
          opt.textContent = option.label;
          input.appendChild(opt);
        });
        input.value = String(step[field.key]);
      } else {
        input = document.createElement("input");
        input.type = field.type;
        if (field.min !== undefined) input.min = field.min;
        if (field.max !== undefined) input.max = field.max;
        if (field.step !== undefined) input.step = field.step;
        input.value = step[field.key];
      }

      input.addEventListener("change", () => {
        let value = field.type === "number" ? Number(input.value) : input.value;
        if (field.type === "select") {
          const asNumber = Number(input.value);
          if (!Number.isNaN(asNumber) && String(asNumber) === input.value) {
            value = asNumber;
          }
        }
        if (field.type === "number") {
          if (Number.isNaN(value)) value = field.min ?? 0;
          if (field.min !== undefined) value = Math.max(field.min, value);
          if (field.max !== undefined) value = Math.min(field.max, value);
          input.value = value;
        }
        step[field.key] = value;
        renderPipeline();
      });

      wrapper.appendChild(input);
      row.appendChild(wrapper);
    });

    const controls = document.createElement("div");
    controls.className = "controls";

    const upBtn = document.createElement("button");
    upBtn.textContent = "Move Up";
    upBtn.disabled = index === 0;
    upBtn.addEventListener("click", () => {
      [pipeline[index - 1], pipeline[index]] = [pipeline[index], pipeline[index - 1]];
      renderPipeline();
    });

    const downBtn = document.createElement("button");
    downBtn.textContent = "Move Down";
    downBtn.disabled = index === pipeline.length - 1;
    downBtn.addEventListener("click", () => {
      [pipeline[index + 1], pipeline[index]] = [pipeline[index], pipeline[index + 1]];
      renderPipeline();
    });

    controls.appendChild(upBtn);
    controls.appendChild(downBtn);

    item.appendChild(header);
    item.appendChild(row);
    item.appendChild(controls);

    pipelineList.appendChild(item);
  });
}

async function uploadImage(file) {
  setStatus("Uploading...");
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE}/api/upload`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Upload failed");
  }

  const result = await response.json();
  imageId = result.id;
  setStatus("Image uploaded");
}

async function runPipeline(endpoint) {
  if (!imageId) {
    setStatus("Upload an image first", true);
    return null;
  }

  setStatus(endpoint === "preview" ? "Generating preview..." : "Applying pipeline...");

  const response = await fetch(`${API_BASE}/api/${endpoint}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ image_id: imageId, pipeline: { steps: pipeline } }),
  });

  if (!response.ok) {
    let message = "Processing failed";
    try {
      const error = await response.json();
      if (Array.isArray(error.detail)) {
        message = error.detail.map((item) => item.msg).join(", ");
      } else {
        message = error.detail || message;
      }
    } catch (err) {
      const text = await response.text();
      if (text) message = text;
    }
    throw new Error(message);
  }

  return response;
}

fileInput.addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  const isAllowedType = ["image/jpeg", "image/png"].includes(file.type);
  const isAllowedSize = file.size <= 10 * 1024 * 1024;

  if (!isAllowedType || !isAllowedSize) {
    originalPreview.removeAttribute("src");
    togglePlaceholder("originalPreview", false);
    setStatus(
      !isAllowedType ? "Only JPEG and PNG files are allowed" : "File exceeds 10MB limit",
      true
    );
    event.target.value = "";
    return;
  }

  originalPreview.src = URL.createObjectURL(file);
  togglePlaceholder("originalPreview", true);
  originalPreview.onload = () => URL.revokeObjectURL(originalPreview.src);

  try {
    await uploadImage(file);
    savedInfo.textContent = "No processed image saved yet.";
    processedPreview.removeAttribute("src");
    togglePlaceholder("processedPreview", false);
  } catch (error) {
    setStatus(error.message, true);
  }
});

addOpBtn.addEventListener("click", () => {
  const selected = opSelect.value;
  pipeline.push(OP_CONFIG[selected].defaults());
  renderPipeline();
});

previewBtn.addEventListener("click", async () => {
  try {
    const response = await runPipeline("preview");
    if (!response) return;

    const blob = await response.blob();
    revokePreviewUrl();
    previewUrl = URL.createObjectURL(blob);
    processedPreview.src = previewUrl;
    togglePlaceholder("processedPreview", true);
    setStatus("Preview ready");
  } catch (error) {
    setStatus(error.message, true);
  }
});

applyBtn.addEventListener("click", async () => {
  try {
    const response = await runPipeline("apply");
    if (!response) return;

    const result = await response.json();
    const fullUrl = `${API_BASE}${result.url}`;
    savedInfo.innerHTML = `
      <div class="saved-card">
        <div class="saved-badge">Saved successfully</div>
        <div class="saved-meta">
          <div>Image ID</div>
          <div class="saved-id">${result.id}</div>
        </div>
        <div class="saved-actions">
          <a class="saved-link" href="${fullUrl}" target="_blank">Open image</a>
          <button class="ghost" id="copyLinkBtn" type="button">Copy link</button>
        </div>
      </div>
    `;
    processedPreview.src = fullUrl;
    togglePlaceholder("processedPreview", true);
    setStatus("Pipeline applied and saved");
    const copyBtn = document.getElementById("copyLinkBtn");
    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(fullUrl);
          copyBtn.textContent = "Link copied";
          setTimeout(() => {
            copyBtn.textContent = "Copy link";
          }, 1500);
        } catch (err) {
          setStatus("Could not copy link", true);
        }
      });
    }
  } catch (error) {
    setStatus(error.message, true);
  }
});

renderPipeline();
togglePlaceholder("originalPreview", false);
togglePlaceholder("processedPreview", false);
