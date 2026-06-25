const medicationCatalog = {
  async request(path, options = {}) {
    const response = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...options
    });
    const payload = await response.json();
    if (!response.ok || payload.ok === false) {
      throw new Error(payload.error || "No se pudo completar la operacion.");
    }
    return payload;
  },

  createNode(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  },

  setStatus(form, message) {
    form.querySelector("[data-status]").textContent = message;
  },

  setMessage(form, selector, message) {
    form.querySelector(selector).textContent = message;
  },

  setManualEnabled(form, enabled) {
    form.querySelectorAll("[data-field]").forEach((field) => {
      field.disabled = !enabled;
    });
    form.querySelector("[data-save-presentation]").disabled = !enabled || !form.dataset.medicationId;
  },

  clearFields(form) {
    form.querySelectorAll("[data-field]").forEach((field) => {
      field.value = "";
    });
    form.dataset.presentationId = "";
    this.setMessage(form, "[data-selected-message]", "Sin presentacion cargada.");
  },

  fillFields(form, presentation) {
    form.querySelector("[data-field='type']").value = presentation.type;
    form.querySelector("[data-field='dose_value']").value = presentation.dose_value;
    form.querySelector("[data-field='dose_unit']").value = presentation.dose_unit;
    form.querySelector("[data-field='default_boxes']").value = presentation.default_boxes;
    form.dataset.presentationId = presentation.id;
    this.setMessage(form, "[data-selected-message]", presentation.label);
  },

  setLoading(form, isLoading) {
    form.dataset.loading = isLoading ? "true" : "false";
    form.querySelector("[data-medication-search]").disabled = isLoading;
    form.querySelector("[data-create-medication]").disabled = isLoading;
    form.querySelector("[data-presentation-area]").ariaBusy = String(isLoading);
  },

  renderMedicationResults(form, medications) {
    const results = form.querySelector("[data-medication-results]");
    results.replaceChildren();
    if (!medications.length) {
      results.classList.add("hidden");
      this.setMessage(form, "[data-search-message]", "Sin resultados. Podes crear el medicamento.");
      return;
    }

    medications.forEach((medication) => {
      const item = this.createNode("li", "");
      const button = this.createNode(
        "button",
        "flex min-h-11 w-full items-center justify-between gap-3 px-3 py-2 text-left text-sm hover:bg-red-50",
      );
      button.type = "button";
      button.dataset.medicationId = medication.id;

      const name = this.createNode("span", "font-medium text-slate-900", medication.display_name);
      const count = this.createNode(
        "span",
        "shrink-0 rounded-md bg-slate-100 px-2 py-1 text-xs text-slate-600",
        `${medication.presentations_count} pres.`
      );
      button.append(name, count);
      button.addEventListener("click", () => this.selectMedication(form, medication));
      item.append(button);
      results.append(item);
    });

    results.classList.remove("hidden");
    this.setMessage(form, "[data-search-message]", "Selecciona un resultado.");
  },

  renderPresentationPlaceholder(form, message) {
    const area = form.querySelector("[data-presentation-area]");
    area.replaceChildren();
    area.append(this.createNode("div", "rounded-md border border-dashed border-slate-300 p-4 text-sm text-slate-500", message));
  },

  renderPresentationCards(form, payload) {
    const area = form.querySelector("[data-presentation-area]");
    area.replaceChildren();

    if (!payload.presentations.length) {
      this.renderPresentationPlaceholder(form, "No hay presentaciones anteriores. Carga los datos manualmente.");
      this.setManualEnabled(form, true);
      this.setStatus(form, "Carga manual");
      return;
    }

    const title = this.createNode("h3", "text-sm font-semibold text-slate-900", `Presentaciones anteriores de ${payload.medication.display_name}`);
    area.append(title);

    const list = this.createNode("div", "grid gap-2");
    payload.presentations.forEach((presentation) => {
      const card = this.createNode("button", "min-h-11 rounded-md border border-slate-200 bg-white p-3 text-left text-sm hover:border-brand-red hover:bg-red-50");
      card.type = "button";
      card.dataset.presentationId = presentation.id;
      const label = presentation.is_default ? `${presentation.label} - predeterminada` : presentation.label;
      card.append(this.createNode("span", "block font-medium text-slate-900", label));
      card.append(this.createNode("span", "mt-1 block text-xs text-slate-500", "Usar esta combinacion completa"));
      card.addEventListener("click", () => {
        this.fillFields(form, presentation);
        this.setManualEnabled(form, false);
        this.setStatus(form, "Presentacion elegida");
      });
      list.append(card);
    });
    area.append(list);

    const selected = payload.presentations.find((item) => item.id === payload.auto_selected_presentation_id);
    if (selected) {
      this.fillFields(form, selected);
      this.setManualEnabled(form, payload.auto_selected_reason !== "single");
      const reason = payload.auto_selected_reason === "default" ? "Predeterminada aplicada" : "Unica presentacion";
      this.setStatus(form, reason);
      return;
    }

    this.clearFields(form);
    this.setManualEnabled(form, false);
    this.setStatus(form, "Elegir presentacion");
  },

  async search(form) {
    const query = form.querySelector("[data-medication-search]").value.trim();
    if (query.length < 2) {
      form.querySelector("[data-medication-results]").classList.add("hidden");
      this.setMessage(form, "[data-search-message]", "Escribi al menos dos letras para buscar.");
      return;
    }
    const token = crypto.randomUUID();
    form.dataset.searchToken = token;
    this.setMessage(form, "[data-search-message]", "Buscando...");
    try {
      const payload = await this.request(`/api/medications/catalog?q=${encodeURIComponent(query)}`);
      if (form.dataset.searchToken !== token) return;
      this.renderMedicationResults(form, payload.medications);
    } catch (error) {
      if (form.dataset.searchToken !== token) return;
      this.setMessage(form, "[data-search-message]", error.message);
    }
  },

  async selectMedication(form, medication) {
    const token = crypto.randomUUID();
    form.dataset.loadToken = token;
    form.dataset.medicationId = medication.id;
    form.querySelector("[data-medication-search]").value = medication.display_name;
    form.querySelector("[data-medication-results]").classList.add("hidden");
    this.clearFields(form);
    this.setManualEnabled(form, false);
    this.setLoading(form, true);
    this.renderPresentationPlaceholder(form, "Cargando presentaciones...");
    this.setStatus(form, "Cargando");

    try {
      const payload = await this.request(`/api/medications/${medication.id}/presentations`);
      if (form.dataset.loadToken !== token) return;
      this.renderPresentationCards(form, payload);
    } catch (error) {
      if (form.dataset.loadToken !== token) return;
      this.renderPresentationPlaceholder(form, error.message);
      this.setStatus(form, "Error");
    } finally {
      if (form.dataset.loadToken === token) this.setLoading(form, false);
    }
  },

  async createMedication(form) {
    const displayName = form.querySelector("[data-medication-search]").value.trim();
    this.setLoading(form, true);
    try {
      const payload = await this.request("/api/medications", {
        method: "POST",
        body: JSON.stringify({ display_name: displayName })
      });
      await this.selectMedication(form, payload.medication);
    } catch (error) {
      this.setMessage(form, "[data-search-message]", error.message);
    } finally {
      this.setLoading(form, false);
    }
  },

  async savePresentation(form) {
    const medicationId = form.dataset.medicationId;
    if (!medicationId) return;
    const body = {
      type: form.querySelector("[data-field='type']").value,
      dose_value: form.querySelector("[data-field='dose_value']").value,
      dose_unit: form.querySelector("[data-field='dose_unit']").value,
      default_boxes: form.querySelector("[data-field='default_boxes']").value
    };

    this.setLoading(form, true);
    try {
      const payload = await this.request(`/api/medications/${medicationId}/presentations`, {
        method: "POST",
        body: JSON.stringify(body)
      });
      this.fillFields(form, payload.presentation);
      this.setManualEnabled(form, false);
      this.setStatus(form, "Presentacion guardada");
    } catch (error) {
      this.setMessage(form, "[data-selected-message]", error.message);
    } finally {
      this.setLoading(form, false);
    }
  },

  bindForm(form) {
    form.querySelector("[data-medication-search]").addEventListener("input", () => this.search(form));
    form.querySelector("[data-create-medication]").addEventListener("click", () => this.createMedication(form));
    form.querySelector("[data-save-presentation]").addEventListener("click", () => this.savePresentation(form));
    form.querySelector("[data-edit-presentation]").addEventListener("click", () => {
      this.setManualEnabled(form, true);
      this.setStatus(form, "Editando");
    });
  },

  init() {
    document.querySelectorAll("[data-medication-form]").forEach((form) => this.bindForm(form));
  }
};

document.addEventListener("DOMContentLoaded", () => {
  document.documentElement.dataset.appReady = "true";
  medicationCatalog.init();
});
