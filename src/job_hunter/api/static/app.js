const $ = (selector) => document.querySelector(selector);

let previewValid = false;
let selectedOfferId = null;

function splitList(value) {
  return value.split(",").map((item) => item.trim()).filter(Boolean);
}

function splitLines(value) {
  return value.split(/\r?\n/).map((item) => item.trim()).filter(Boolean);
}

function parseJsonList(value, label) {
  const trimmed = value.trim();
  if (!trimmed) return [];
  let parsed;
  try {
    parsed = JSON.parse(trimmed);
  } catch {
    throw new Error(`${label} debe ser JSON válido.`);
  }
  if (!Array.isArray(parsed)) {
    throw new Error(`${label} debe ser una lista JSON.`);
  }
  return parsed;
}

async function readError(response, fallback) {
  let detail = "";
  try {
    const data = await response.json();
    if (typeof data.detail === "string") {
      detail = data.detail;
    } else if (Array.isArray(data.detail)) {
      detail = data.detail
        .map((item) => {
          if (typeof item === "string") return item;
          const location = Array.isArray(item.loc)
            ? item.loc.filter((part) => part !== "body").join(".")
            : "";
          const message = item.msg || "Dato no válido";
          return location ? `${location}: ${message}` : message;
        })
        .join("; ");
    }
  } catch {
    // Respuesta no JSON: se conserva el mensaje local.
  }
  const suffix = detail ? `: ${detail}` : "";
  return `${fallback} (HTTP ${response.status})${suffix}`;
}

function fillProfileForm(profile) {
  $("#profile-country").value = profile.country_of_residence || "";
  $("#profile-eligible-countries").value = (profile.eligible_hiring_countries || []).join(", ");
  $("#profile-modalities").value = (profile.work_modalities || []).join(", ");
  $("#profile-roles").value = (profile.target_roles || []).join(", ");
  $("#profile-seniority").value = (profile.target_seniority || []).join(", ");
  $("#profile-schedules").value = (profile.target_schedules || []).join(", ");
  $("#profile-experience").value = profile.commercial_experience_months ?? 0;
  $("#profile-skills").value = (profile.skills || [])
    .map((item) => (typeof item === "string" ? item : item.name || ""))
    .join("\n");
  $("#profile-languages").value = (profile.languages || [])
    .map((item) => (typeof item === "string" ? item : `${item.language || ""}:${item.level || ""}`))
    .join("\n");
  $("#profile-education").value = JSON.stringify(profile.education || [], null, 2);
  $("#profile-projects").value = JSON.stringify(profile.projects || [], null, 2);
}

function profilePayloadFromForm() {
  const skills = splitLines($("#profile-skills").value).map((name) => ({ name }));
  const languages = splitLines($("#profile-languages").value).map((entry) => {
    const [language, ...level] = entry.split(":");
    return { language: language.trim(), level: level.join(":").trim() };
  });

  return {
    country_of_residence: $("#profile-country").value.trim(),
    eligible_hiring_countries: splitList($("#profile-eligible-countries").value),
    work_modalities: splitList($("#profile-modalities").value),
    target_roles: splitList($("#profile-roles").value),
    target_seniority: splitList($("#profile-seniority").value),
    target_schedules: splitList($("#profile-schedules").value),
    education: parseJsonList($("#profile-education").value, "Formación"),
    skills,
    languages,
    commercial_experience_months: Number.parseInt($("#profile-experience").value, 10) || 0,
    projects: parseJsonList($("#profile-projects").value, "Proyectos"),
  };
}

async function loadProfile() {
  const profileStatus = $("#profile-status");
  profileStatus.textContent = "Cargando perfil…";

  try {
    const response = await fetch("/profile");
    if (response.status === 404) {
      profileStatus.textContent = "No hay perfil guardado. Puedes crearlo con este formulario.";
      return;
    }
    if (!response.ok) {
      throw new Error(await readError(response, "No se pudo cargar el perfil."));
    }
    const profile = await response.json();
    fillProfileForm(profile);
    profileStatus.textContent = "Perfil cargado.";
  } catch (error) {
    profileStatus.textContent = error.message;
  }
}

async function saveProfile(event) {
  event.preventDefault();
  const profileStatus = $("#profile-status");
  let payload;

  try {
    payload = profilePayloadFromForm();
  } catch (error) {
    profileStatus.textContent = error.message;
    return;
  }

  profileStatus.textContent = "Guardando perfil…";

  try {
    const response = await fetch("/profile", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      throw new Error(await readError(response, "No se pudo guardar el perfil."));
    }
    fillProfileForm(await response.json());
    profileStatus.textContent = "Perfil guardado.";
  } catch (error) {
    profileStatus.textContent = error.message;
  }
}

function offerLabel(offer) {
  const firstLine = String(offer.text || "").split(/\r?\n/)[0].trim();
  const summary = firstLine.length > 60 ? `${firstLine.slice(0, 57)}…` : firstLine;
  return [offer.id, summary || offer.url || "Sin texto"].join(" · ");
}

async function loadOffers() {
  const offersStatus = $("#offers-status");
  const offersList = $("#offers-list");
  offersStatus.textContent = "Cargando ofertas…";

  try {
    const offersResponse = await fetch("/offers");
    if (!offersResponse.ok) {
      throw new Error(await readError(offersResponse, "No se pudieron cargar las ofertas"));
    }
    const offers = await offersResponse.json();
    offersList.replaceChildren();

    if (!offers.length) {
      offersStatus.textContent = "Sin ofertas. Importa una oferta para empezar.";
      return;
    }

    offersStatus.textContent = `${offers.length} oferta(s).`;
    offers.forEach((offer) => {
      const item = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.className = "offer-button";
      button.textContent = offerLabel(offer);
      button.addEventListener("click", () => selectOffer(offer.id));
      item.append(button);
      offersList.append(item);
    });
  } catch (error) {
    offersStatus.textContent = `Error al cargar ofertas: ${error.message}`;
  }
}

const OFFER_DETAIL_FIELDS = [
  ["work_modality", "Modalidad"],
  ["pais", "País"],
  ["idioma_requerido", "Idioma requerido"],
  ["nivel_idioma_requerido", "Nivel de idioma"],
  ["experiencia_obligatoria_meses", "Experiencia obligatoria (meses)"],
  ["tecnologias_requeridas", "Tecnologías"],
  ["educacion_obligatoria", "Formación obligatoria"],
];

function renderOfferDetail(offer) {
  const detail = $("#offer-detail");
  const heading = document.createElement("h3");
  heading.textContent = `Oferta ${offer.id}`;

  const meta = document.createElement("p");
  meta.textContent = `Fuente: ${offer.source || "unknown"} · URL: ${offer.url || "Sin URL"} · Capturada: ${offer.captured_at || "unknown"}`;

  const inferredHeading = document.createElement("h4");
  inferredHeading.textContent = "Campos inferidos";
  const fields = document.createElement("dl");
  fields.className = "preview-fields";
  OFFER_DETAIL_FIELDS.forEach(([key, label]) => {
    const term = document.createElement("dt");
    term.textContent = label;
    const value = document.createElement("dd");
    value.textContent = formatValue(offer[key]);
    fields.append(term, value);
  });

  const originalHeading = document.createElement("h4");
  originalHeading.textContent = "Texto original";
  const original = document.createElement("pre");
  original.className = "offer-original-text";
  original.textContent = offer.text || "";

  detail.replaceChildren(heading, meta, inferredHeading, fields, originalHeading, original);
}

function hideDeleteConfirmation() {
  $("#delete-confirm").hidden = true;
  $("#delete-confirm-text").textContent = "";
}

async function selectOffer(offerId) {
  const detail = $("#offer-detail");
  const evaluationResult = $("#evaluation-result");
  selectedOfferId = null;
  $("#request-delete-offer").disabled = true;
  $("#evaluate-offer").disabled = true;
  hideDeleteConfirmation();
  $("#offer-action-status").textContent = "";
  evaluationResult.textContent = "Selecciona una oferta y pulsa Evaluar.";
  detail.textContent = "Cargando oferta…";

  try {
    const response = await fetch(`/offers/${encodeURIComponent(offerId)}`);
    if (!response.ok) {
      throw new Error(await readError(response, "No se pudo cargar la oferta"));
    }
    const offer = await response.json();
    selectedOfferId = offer.id;
    $("#request-delete-offer").disabled = false;
    $("#evaluate-offer").disabled = false;
    renderOfferDetail(offer);
  } catch (error) {
    detail.textContent = `Error al cargar la oferta: ${error.message}`;
    evaluationResult.textContent = "No hay una oferta seleccionada para evaluar.";
  }
}

function requestDeleteOffer() {
  const actionStatus = $("#offer-action-status");
  if (!selectedOfferId) {
    actionStatus.textContent = "Selecciona una oferta antes de borrar.";
    return;
  }
  $("#delete-confirm-text").textContent = `¿Borrar la oferta ${selectedOfferId}? Esta acción no se puede deshacer.`;
  $("#confirm-delete-offer").disabled = false;
  $("#cancel-delete-offer").disabled = false;
  $("#delete-confirm").hidden = false;
  $("#request-delete-offer").disabled = true;
  actionStatus.textContent = "Confirma o cancela el borrado.";
  $("#confirm-delete-offer").focus();
}

function cancelDeleteOffer() {
  hideDeleteConfirmation();
  $("#request-delete-offer").disabled = !selectedOfferId;
  $("#offer-action-status").textContent = selectedOfferId ? "Borrado cancelado." : "";
}

async function confirmDeleteOffer() {
  const actionStatus = $("#offer-action-status");
  if (!selectedOfferId) {
    actionStatus.textContent = "Selecciona una oferta antes de borrar.";
    return;
  }
  const offerId = selectedOfferId;
  $("#confirm-delete-offer").disabled = true;
  $("#cancel-delete-offer").disabled = true;
  actionStatus.textContent = `Borrando oferta ${offerId}…`;

  try {
    const response = await fetch(`/offers/${encodeURIComponent(offerId)}`, {
      method: "DELETE",
    });
    if (!response.ok) {
      throw new Error(await readError(response, "No se pudo borrar la oferta"));
    }
    selectedOfferId = null;
    hideDeleteConfirmation();
    $("#request-delete-offer").disabled = true;
    $("#evaluate-offer").disabled = true;
    $("#offer-detail").textContent = "Selecciona una oferta para ver el detalle.";
    $("#evaluation-result").textContent = "Selecciona una oferta.";
    actionStatus.textContent = `Oferta ${offerId} borrada.`;
    await loadOffers();
  } catch (error) {
    actionStatus.textContent = `Error al borrar: ${error.message}`;
    $("#confirm-delete-offer").disabled = false;
    $("#cancel-delete-offer").disabled = false;
  }
}

function setImportAvailability(ready) {
  previewValid = ready;
  $("#import-offer").disabled = !ready;
}

function invalidatePreview() {
  if (!previewValid) return;
  setImportAvailability(false);
  $("#import-status").textContent = "La oferta cambió. Vuelve a previsualizar antes de importar.";
}

async function importOffer() {
  const text = $("#offer-text").value;
  const url = $("#offer-url").value.trim();
  const importStatus = $("#import-status");
  const importButton = $("#import-offer");

  if (!previewValid) {
    importStatus.textContent = "Previsualiza la oferta antes de confirmar la importación.";
    return;
  }
  if (!text.trim()) {
    importStatus.textContent = "El texto de la oferta no puede estar vacío.";
    return;
  }

  importButton.disabled = true;
  importStatus.textContent = "Importando oferta…";

  try {
    const response = await fetch("/offers/import", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(url ? { text, url } : { text }),
    });
    if (!response.ok) {
      throw new Error(await readError(response, "No se pudo importar la oferta"));
    }
    const result = await response.json();
    const offerId = result.offer && result.offer.id ? result.offer.id : "sin id";
    if (result.persisted) {
      importStatus.textContent = `Oferta ${offerId} importada correctamente.`;
    } else {
      importStatus.textContent = `Ya existía una oferta con esa URL (${offerId}); no se creó un duplicado.`;
    }
    setImportAvailability(false);
    await loadOffers();
  } catch (error) {
    importStatus.textContent = `Error al importar: ${error.message}`;
    importButton.disabled = !previewValid;
  }
}

const PREVIEW_FIELDS = [
  ["title", "Puesto"],
  ["company", "Empresa"],
  ["work_modality", "Modalidad"],
  ["country", "País"],
  ["salary_min", "Salario mínimo"],
  ["salary_max", "Salario máximo"],
  ["salary_currency", "Moneda"],
  ["technologies", "Tecnologías"],
  ["language", "Idioma"],
  ["language_level", "Nivel de idioma"],
  ["experience_months", "Experiencia obligatoria (meses)"],
  ["education_required", "Formación obligatoria"],
  ["sufficient_for_evaluation", "Suficiente para evaluar"],
];

function formatValue(value) {
  if (value === null || value === undefined || value === "") return "unknown";
  if (Array.isArray(value)) {
    return value.length ? value.join(", ") : "unknown";
  }
  if (typeof value === "boolean") return value ? "Sí" : "No";
  return String(value);
}

function appendTextList(container, title, values, emptyText) {
  const heading = document.createElement("h3");
  heading.textContent = title;
  const list = document.createElement("ul");
  const items = Array.isArray(values) ? values : [];
  if (!items.length) {
    const item = document.createElement("li");
    item.textContent = emptyText;
    list.append(item);
  } else {
    items.forEach((value) => {
      const item = document.createElement("li");
      item.textContent = String(value);
      list.append(item);
    });
  }
  container.append(heading, list);
}

function renderPreview(parsed) {
  const previewResult = $("#preview-result");
  previewResult.replaceChildren();

  const summary = document.createElement("p");
  summary.textContent = parsed.sufficient_for_evaluation
    ? "Vista previa lista. No se ha guardado nada."
    : "Vista previa lista con información insuficiente para evaluar. No se ha guardado nada.";

  const fields = document.createElement("dl");
  fields.className = "preview-fields";
  PREVIEW_FIELDS.forEach(([key, label]) => {
    const term = document.createElement("dt");
    term.textContent = label;
    const value = document.createElement("dd");
    value.textContent = formatValue(parsed[key]);
    fields.append(term, value);
  });

  previewResult.append(summary, fields);
  appendTextList(previewResult, "Campos desconocidos", parsed.unknown_fields, "Ninguno");
  appendTextList(previewResult, "Advertencias", parsed.warnings, "Sin advertencias");
}

async function previewOffer() {
  const text = $("#offer-text").value;
  const url = $("#offer-url").value.trim();
  const previewResult = $("#preview-result");
  const previewButton = $("#preview-offer");

  if (!text.trim()) {
    previewResult.textContent = "El texto de la oferta no puede estar vacío.";
    setImportAvailability(false);
    return;
  }

  previewResult.textContent = "Preparando vista previa…";
  $("#import-status").textContent = "";
  setImportAvailability(false);
  previewButton.disabled = true;

  try {
    const response = await fetch("/offers/preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(url ? { text, url } : { text }),
    });
    if (!response.ok) {
      throw new Error(await readError(response, "No se pudo analizar el texto"));
    }
    const result = await response.json();
    if (result.persisted) {
      throw new Error("La vista previa no debe persistir ofertas.");
    }
    if (!result.parsed) {
      throw new Error("La respuesta de vista previa no contiene datos analizados.");
    }
    renderPreview(result.parsed);
    setImportAvailability(true);
    $("#import-status").textContent = "Revisa la vista previa y confirma para guardar.";
  } catch (error) {
    previewResult.textContent = `Error al previsualizar: ${error.message}`;
  } finally {
    previewButton.disabled = false;
  }
}

const BREAKDOWN_BLOCKS = [
  ["Tecnologías", 40],
  ["Experiencia", 20],
  ["Idiomas", 20],
  ["Ubicación", 10],
  ["Formación", 10],
];

function extractBreakdownPoints(reasons, label) {
  const items = Array.isArray(reasons) ? reasons : [];
  for (const reason of items) {
    const match = String(reason).match(/^(.+?)\s+(\d+)\/(\d+)(?::|$)/);
    if (match && match[1] === label) return Number(match[2]);
  }
  return null;
}

function renderEvaluation(result) {
  const evaluationResult = $("#evaluation-result");
  evaluationResult.replaceChildren();

  const summary = document.createElement("p");
  const labels = { compatible: "Compatible", descartada: "Descartada" };
  summary.textContent = `Resultado: ${labels[result.recommendation] || result.recommendation || "unknown"}`;

  const score = document.createElement("p");
  score.textContent = result.score === null || result.score === undefined
    ? "Puntuación: sin puntuación (score=null)"
    : `Puntuación: ${result.score}/100`;
  evaluationResult.append(summary, score);

  if (result.incompatibility) {
    const incompatibility = document.createElement("p");
    incompatibility.className = "evaluation-incompatibility";
    incompatibility.textContent = `Incompatibilidad: ${result.incompatibility}`;
    evaluationResult.append(incompatibility);
  }

  const breakdownHeading = document.createElement("h3");
  breakdownHeading.textContent = "Desglose";
  const breakdown = document.createElement("dl");
  breakdown.className = "evaluation-breakdown";
  BREAKDOWN_BLOCKS.forEach(([label, maximum]) => {
    const points = extractBreakdownPoints(result.reasons, label);
    const block = document.createElement("div");
    block.className = "breakdown-block";
    const term = document.createElement("dt");
    term.textContent = label;
    const value = document.createElement("dd");
    value.textContent = points === null ? `—/${maximum} pts` : `${points}/${maximum} pts`;
    block.append(term, value);
    breakdown.append(block);
  });
  evaluationResult.append(breakdownHeading, breakdown);

  const priority = document.createElement("p");
  priority.className = result.manual_review_priority ? "evaluation-priority" : "hint";
  priority.textContent = result.manual_review_priority
    ? "Revisión manual prioritaria: Sí"
    : "Revisión manual prioritaria: No";
  evaluationResult.append(priority);

  appendTextList(evaluationResult, "Motivos", result.reasons, "Sin motivos");
  appendTextList(evaluationResult, "Carencias", result.gaps, "Sin carencias");
  appendTextList(evaluationResult, "Advertencias", result.warnings, "Sin advertencias");

  const note = document.createElement("p");
  note.className = "hint";
  note.textContent = "Resultado vigente recalculado; no se guarda historial.";
  evaluationResult.append(note);
}

async function evaluateOffer() {
  const evaluationResult = $("#evaluation-result");
  const evaluateButton = $("#evaluate-offer");

  if (!selectedOfferId) {
    evaluationResult.textContent = "Selecciona una oferta antes de evaluar.";
    return;
  }

  evaluateButton.disabled = true;
  evaluationResult.textContent = "Evaluando oferta…";

  try {
    const response = await fetch(`/offers/${encodeURIComponent(selectedOfferId)}/evaluate`, {
      method: "POST",
    });
    if (!response.ok) {
      throw new Error(await readError(response, "No se pudo evaluar la oferta"));
    }
    renderEvaluation(await response.json());
  } catch (error) {
    evaluationResult.textContent = `Error al evaluar: ${error.message}`;
  } finally {
    evaluateButton.disabled = !selectedOfferId;
  }
}

window.addEventListener("DOMContentLoaded", () => {
  loadProfile();
  loadOffers();
  $("#profile-form").addEventListener("submit", saveProfile);
  $("#preview-offer").addEventListener("click", previewOffer);
  $("#import-offer").addEventListener("click", importOffer);
  $("#evaluate-offer").addEventListener("click", evaluateOffer);
  $("#request-delete-offer").addEventListener("click", requestDeleteOffer);
  $("#confirm-delete-offer").addEventListener("click", confirmDeleteOffer);
  $("#cancel-delete-offer").addEventListener("click", cancelDeleteOffer);
  $("#offer-text").addEventListener("input", invalidatePreview);
  $("#offer-url").addEventListener("input", invalidatePreview);
});
