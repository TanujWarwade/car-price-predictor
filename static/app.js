(() => {
  const data = JSON.parse(document.getElementById("initial-data").textContent);
  const COMPANY_MODELS = data.company_models || {};

  const companySelect = document.getElementById("company-select");
  const modelSelect = document.getElementById("model-select");
  const yearSelect = document.getElementById("year-select");
  const fuelPills = document.getElementById("fuel-pills");
  const fuelInput = document.getElementById("fuel-input");
  const kmsInput = document.getElementById("kms-input");
  const form = document.getElementById("predict-form");
  const predictBtn = document.getElementById("predict-btn");
  const errorBox = document.getElementById("form-error");
  const resultBox = document.getElementById("result-box");
  const resultPrice = document.getElementById("result-price");
  const resultSub = document.getElementById("result-sub");

  function loadModels(company) {
    const models = COMPANY_MODELS[company] || [];
    modelSelect.innerHTML = "";
    models.forEach((m) => {
      const opt = document.createElement("option");
      opt.value = m;
      opt.textContent = m;
      modelSelect.appendChild(opt);
    });
  }

  function animatePrice(el, target) {
    const duration = 350;
    const startTime = performance.now();
    function frame(now) {
      const progress = Math.min(1, (now - startTime) / duration);
      const eased = 1 - Math.pow(1 - progress, 3);
      const val = Math.round(target * eased);
      el.textContent = `₹${val.toLocaleString("en-IN")}`;
      if (progress < 1) requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  companySelect.addEventListener("change", () => {
    loadModels(companySelect.value);
  });

  fuelPills.querySelectorAll(".fuel-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      fuelInput.value = btn.dataset.fuel;
      fuelPills.querySelectorAll(".fuel-pill").forEach((b) => {
        const active = b === btn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", active ? "true" : "false");
      });
    });
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.classList.add("hidden");

    const payload = {
      company: companySelect.value,
      name: modelSelect.value,
      year: parseInt(yearSelect.value, 10),
      kms_driven: parseInt(kmsInput.value, 10),
      fuel_type: fuelInput.value,
    };

    predictBtn.disabled = true;
    predictBtn.querySelector("span").textContent = "Calculating...";

    try {
      const res = await fetch("/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const json = await res.json();

      if (!res.ok) {
        errorBox.textContent = json.error || "Something went wrong.";
        errorBox.classList.remove("hidden");
        return;
      }

      resultBox.classList.remove("hidden");
      animatePrice(resultPrice, json.predicted_price);
      resultSub.textContent = json.formatted_lakh;
    } catch {
      errorBox.textContent = "Server se connect nahi ho pa raha.";
      errorBox.classList.remove("hidden");
    } finally {
      predictBtn.disabled = false;
      predictBtn.querySelector("span").textContent = "Predict Price";
    }
  });

  if (COMPANY_MODELS["Maruti"]) {
    companySelect.value = "Maruti";
  }
  loadModels(companySelect.value);
})();
