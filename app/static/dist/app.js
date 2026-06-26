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

const requestForm = {
  createNode(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  },

  field(item, name) {
    return item.querySelector(`[data-item-field='${name}']`);
  },

  setItemMessage(item, message) {
    item.querySelector("[data-item-message]").textContent = message;
  },

  addOption(select, value, text, data = {}) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = text;
    Object.entries(data).forEach(([key, itemValue]) => {
      option.dataset[key] = itemValue;
    });
    select.append(option);
    return option;
  },

  renumber(root) {
    root.querySelectorAll("[data-request-item]").forEach((item, index) => {
      item.querySelector("[data-item-title]").textContent = `Medicamento ${index + 1}`;
      item.querySelector("[data-remove-item]").disabled = root.querySelectorAll("[data-request-item]").length === 1;
    });
  },

  addItem(root) {
    const template = root.querySelector("[data-request-item-template]");
    const item = template.content.firstElementChild.cloneNode(true);
    root.querySelector("[data-request-items]").append(item);
    this.bindItem(root, item);
    this.renumber(root);
    this.updateSummary(root);
  },

  clearItemFields(item) {
    item.dataset.presentationId = "";
    ["presentation_type", "dose_value", "dose_unit", "boxes"].forEach((name) => {
      this.field(item, name).value = "";
    });
  },

  fillItemFromPresentation(item, presentation) {
    item.dataset.presentationId = presentation.id;
    this.field(item, "presentation_type").value = presentation.type;
    this.field(item, "dose_value").value = presentation.dose_value;
    this.field(item, "dose_unit").value = presentation.dose_unit;
    this.field(item, "boxes").value = presentation.default_boxes;
    this.setItemMessage(item, presentation.label);
  },

  async loadPresentations(root, item) {
    const medicationId = item.querySelector("[data-item-medication]").value;
    const select = item.querySelector("[data-item-presentation]");
    select.replaceChildren();
    this.clearItemFields(item);
    if (!medicationId) {
      this.addOption(select, "", "Selecciona medicamento");
      select.disabled = true;
      this.updateSummary(root);
      return;
    }

    this.addOption(select, "", "Cargando...");
    select.disabled = true;
    const token = crypto.randomUUID();
    item.dataset.loadToken = token;
    try {
      const payload = await medicationCatalog.request(`/api/medications/${medicationId}/presentations`);
      if (item.dataset.loadToken !== token) return;
      item.dataset.presentations = JSON.stringify(payload.presentations);
      select.replaceChildren();
      this.addOption(select, "", payload.presentations.length ? "Elegir presentacion" : "Carga manual");
      payload.presentations.forEach((presentation) => {
        this.addOption(select, String(presentation.id), presentation.label);
      });
      select.disabled = false;

      const selected = payload.presentations.find((presentation) => presentation.id === payload.auto_selected_presentation_id);
      if (selected) {
        select.value = String(selected.id);
        this.fillItemFromPresentation(item, selected);
      } else {
        this.setItemMessage(item, payload.presentations.length ? "Elige una presentacion." : "Carga una presentacion manual.");
      }
    } catch (error) {
      if (item.dataset.loadToken !== token) return;
      select.replaceChildren();
      this.addOption(select, "", "Error al cargar");
      this.setItemMessage(item, error.message);
    } finally {
      this.updateSummary(root);
    }
  },

  selectPresentation(root, item) {
    const presentationId = item.querySelector("[data-item-presentation]").value;
    const presentations = JSON.parse(item.dataset.presentations || "[]");
    const presentation = presentations.find((entry) => String(entry.id) === presentationId);
    if (presentation) {
      this.fillItemFromPresentation(item, presentation);
    } else {
      item.dataset.presentationId = "";
      this.setItemMessage(item, "Carga una presentacion manual.");
    }
    this.updateSummary(root);
  },

  getItemPayload(item) {
    return {
      medication_id: item.querySelector("[data-item-medication]").value,
      presentation_id: item.dataset.presentationId || null,
      presentation_type: this.field(item, "presentation_type").value,
      dose_value: this.field(item, "dose_value").value,
      dose_unit: this.field(item, "dose_unit").value,
      boxes: this.field(item, "boxes").value,
      save_as_new_presentation: item.querySelector("[data-save-as-new]").checked
    };
  },

  updateSummary(root) {
    const summary = root.querySelector("[data-request-summary]");
    summary.replaceChildren();
    root.querySelectorAll("[data-request-item]").forEach((item, index) => {
      const medication = item.querySelector("[data-item-medication]");
      const name = medication.selectedOptions[0]?.textContent || "Medicamento";
      const type = this.field(item, "presentation_type").value || "tipo";
      const dose = this.field(item, "dose_value").value || "dosis";
      const unit = this.field(item, "dose_unit").value || "unidad";
      const boxes = this.field(item, "boxes").value || "cajas";
      summary.append(this.createNode("li", "", `${index + 1}. ${name}: ${type}, ${dose} ${unit}, ${boxes} caja(s)`));
    });
  },

  validate(root) {
    const doctorId = root.querySelector("[data-request-doctor]").value;
    if (!doctorId) return "Selecciona un medico.";
    if (!root.querySelectorAll("[data-request-item]").length) return "Agrega al menos un medicamento.";
    for (const item of root.querySelectorAll("[data-request-item]")) {
      const payload = this.getItemPayload(item);
      if (!payload.medication_id || !payload.presentation_type || !payload.dose_value || !payload.dose_unit || !payload.boxes) {
        return "Completa todos los datos de cada medicamento.";
      }
    }
    return "";
  },

  async save(root) {
    const message = root.querySelector("[data-request-message]");
    const button = root.querySelector("[data-save-request]");
    const validation = this.validate(root);
    if (validation) {
      message.textContent = validation;
      return;
    }

    button.disabled = true;
    message.textContent = "Guardando solicitud...";
    const body = {
      doctor_id: root.querySelector("[data-request-doctor]").value,
      allow_duplicates: root.querySelector("[data-allow-duplicates]").checked,
      items: Array.from(root.querySelectorAll("[data-request-item]")).map((item) => this.getItemPayload(item))
    };

    try {
      const payload = await medicationCatalog.request("/api/requests", {
        method: "POST",
        body: JSON.stringify(body)
      });
      message.textContent = `Solicitud ${payload.request.public_code} guardada. Abriendo vista previa...`;
      window.location.href = `/solicitudes/${payload.request.id}/correo`;
    } catch (error) {
      message.textContent = error.message;
      button.disabled = false;
    }
  },

  bindItem(root, item) {
    item.querySelector("[data-item-medication]").addEventListener("change", () => this.loadPresentations(root, item));
    item.querySelector("[data-item-presentation]").addEventListener("change", () => this.selectPresentation(root, item));
    item.querySelector("[data-remove-item]").addEventListener("click", () => {
      item.remove();
      this.renumber(root);
      this.updateSummary(root);
    });
    item.querySelectorAll("[data-item-field]").forEach((field) => {
      field.addEventListener("input", () => this.updateSummary(root));
    });
  },

  init() {
    document.querySelectorAll("[data-request-form]").forEach((root) => {
      root.querySelector("[data-add-item]").addEventListener("click", () => this.addItem(root));
      root.querySelector("[data-request-editor]").addEventListener("submit", (event) => {
        event.preventDefault();
        this.save(root);
      });
      this.addItem(root);
    });
  }
};

const emailPreview = {
  init() {
    document.querySelectorAll("[data-email-preview]").forEach((root) => {
      const form = root.querySelector("[data-email-form]");
      const button = root.querySelector("[data-send-email]");
      const message = root.querySelector("[data-email-message]");
      const status = root.querySelector("[data-request-status]");

      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        button.disabled = true;
        message.textContent = "Enviando correo...";

        try {
          const payload = await medicationCatalog.request(`/api/requests/${root.dataset.requestId}/email/send`, {
            method: "POST",
            body: JSON.stringify({
              subject: root.querySelector("[data-email-subject]").value,
              note: root.querySelector("[data-email-note]").value
            })
          });
          status.textContent = payload.outbox.status === "SENT" ? "SENT" : "EMAIL_ERROR";
          if (payload.outbox.status === "SENT") {
            message.textContent = "Correo enviado correctamente.";
          } else {
            message.textContent = payload.outbox.last_error || "El envio fallo y quedo en bandeja para reintentar.";
            button.disabled = false;
          }
        } catch (error) {
          message.textContent = error.message;
          button.disabled = false;
        }
      });
    });
  }
};

const outboxPage = {
  init() {
    document.querySelectorAll("[data-outbox-message]").forEach((card) => {
      const button = card.querySelector("[data-retry-outbox]");
      if (!button) return;

      button.addEventListener("click", async () => {
        button.disabled = true;
        const status = card.querySelector("[data-outbox-status]");
        const attempts = card.querySelector("[data-outbox-attempts]");
        const sent = card.querySelector("[data-outbox-sent]");
        const error = card.querySelector("[data-outbox-error]");
        status.textContent = "PROCESSING";
        error.textContent = "";

        try {
          const payload = await medicationCatalog.request(`/api/outbox/${card.dataset.outboxId}/retry`, {
            method: "POST",
            body: JSON.stringify({})
          });
          status.textContent = payload.outbox.status;
          attempts.textContent = String(payload.outbox.attempts);
          sent.textContent = payload.outbox.sent_at || "Pendiente";
          error.textContent = payload.outbox.last_error || "";
          if (payload.outbox.status !== "SENT") {
            button.disabled = false;
          }
        } catch (requestError) {
          status.textContent = "ERROR";
          error.textContent = requestError.message;
          button.disabled = false;
        }
      });
    });
  }
};

const requestDetail = {
  init() {
    document.querySelectorAll("[data-request-item-status]").forEach((card) => {
      const select = card.querySelector("[data-item-status-select]");
      const button = card.querySelector("[data-save-item-status]");
      const message = card.querySelector("[data-item-status-message]");
      const label = card.querySelector("[data-item-status-label]");

      button.addEventListener("click", async () => {
        button.disabled = true;
        message.textContent = "Guardando estado...";

        try {
          const payload = await medicationCatalog.request(`/api/request-items/${card.dataset.itemId}/status`, {
            method: "PUT",
            body: JSON.stringify({ status: select.value })
          });
          label.textContent = payload.item.status_label;
          message.textContent = payload.audit_created ? "Estado actualizado y auditado." : "El estado no tenia cambios.";
        } catch (error) {
          message.textContent = error.message;
        } finally {
          button.disabled = false;
        }
      });
    });
  }
};

document.addEventListener("DOMContentLoaded", () => {
  document.documentElement.dataset.appReady = "true";
  medicationCatalog.init();
  requestForm.init();
  emailPreview.init();
  outboxPage.init();
  requestDetail.init();
});
