/* ============================================================
   IIA · Fichas de profesión
   Each ficha reads site/grupos/<NN>.json for its reference
   groups. Editorial copy lives in PAGE_CONFIGS; every figure
   comes from the data files and carries its source and year.
   ============================================================ */

(function () {
  "use strict";

  const PAGE_CONFIGS = {
    abogado: {
      title: "¿Cómo cambia el trabajo de abogado con la IA?",
      audience: "abogado",
      summary: [
        "La exposición estimada del grupo de profesionales en derecho es alta, y encaja con un trabajo intensivo en documentación, búsqueda y redacción. La idea de esta ficha no es adivinar sustitución, sino localizar qué parte del trabajo cambia antes.",
        "La parte más resistente del oficio sigue concentrándose en estrategia, negociación, relación con el cliente y responsabilidad final ante órganos administrativos o judiciales.",
      ],
      scopeNote: "El empleo y el salario son los del grupo 25, Profesionales en derecho. Los contratos, los demandantes y las tareas son los de la ocupación 2511, Abogados.",
      referenceGroups: ["25"],
      focusOccupations: ["2511"],
      interpretationNote: "Las listas siguientes son una síntesis editorial basada en las tareas oficiales del SEPE y en la estimación de exposición a la IA de este proyecto. No son una predicción cerrada.",
      acceleratedTasks: [
        "Búsqueda inicial de jurisprudencia, normativa y precedentes para acotar un caso antes de la revisión humana.",
        "Redacción base de escritos, contratos, resúmenes y documentación repetitiva con plantillas supervisadas.",
        "Clasificación de pruebas, cronologías y extracción de hechos relevantes de expedientes largos.",
        "Preparación de borradores de due diligence, compliance o revisión documental a gran escala.",
      ],
      humanTasks: [
        "Estrategia procesal, interpretación fina del caso y definición de riesgos legales asumibles.",
        "Negociación con la otra parte, relación con el cliente y gestión de contexto sensible o ambiguo.",
        "Representación ante tribunales u órganos administrativos y asunción de responsabilidad profesional.",
        "Decidir cuándo un borrador automatizado es insuficiente, erróneo o jurídicamente peligroso.",
      ],
      learning: [
        "Trabajar con asistentes jurídicos de IA sin perder trazabilidad de fuentes y citas.",
        "Diseñar flujos de revisión documental y de borradores con control humano obligatorio.",
        "Reforzar criterio, supervisión y validación final, no solo velocidad de producción.",
        "Aprender herramientas de búsqueda, resumen y comparación de textos con estándares de despacho o empresa.",
      ],
    },
    periodista: {
      title: "¿Cómo cambia el trabajo de periodista con la IA?",
      audience: "periodista",
      summary: [
        "La IA entra primero por monitorización, transcripción, redacción base y empaquetado de información repetitiva.",
        "La parte difícil de automatizar sigue siendo salir, entrevistar, contrastar, decidir qué importa y asumir criterio editorial.",
      ],
      scopeNote: "Los periodistas tienen ocupación propia en la clasificación oficial (2922), con sus contratos, demandantes, tareas y estimación de exposición a la IA. El empleo y el salario son los del grupo 29, Profesionales de la cultura y el espectáculo, y sirven de referencia.",
      referenceGroups: ["29"],
      focusOccupations: ["2922"],
      interpretationNote: "La exposición alta aquí debe leerse como cambio fuerte de tareas digitales, no como desaparición automática del periodismo.",
      acceleratedTasks: [
        "Seguimiento de agenda, clipping, transcripción y resumen de ruedas de prensa, documentos y entrevistas.",
        "Redacción base de notas breves, entradillas, titulares alternativos y versiones para distintos canales.",
        "Agrupación de antecedentes, cronologías y extracción de citas o cifras de documentos largos.",
        "Adaptación rápida de piezas a formatos de newsletter, SEO, redes o alertas internas.",
      ],
      humanTasks: [
        "Encontrar historias, verificar testimonios y distinguir señal de ruido en contextos ambiguos.",
        "Entrevistar, repreguntar y detectar contradicciones o zonas opacas que una máquina no presencia.",
        "Asumir criterio editorial, responsabilidad reputacional y decisión final sobre qué se publica.",
        "Construir confianza con fuentes y lectores en temas sensibles o de alta incertidumbre.",
      ],
      learning: [
        "Usar IA para documentación y preparación sin delegar contraste ni edición final.",
        "Reforzar verificación, atribución de fuentes y disciplina de fact-checking.",
        "Aprender flujos de trabajo multimodales: transcripción, clipping, resumen y edición asistida.",
        "Desarrollar especialización temática, acceso a fuentes y criterio propio como activo diferencial.",
      ],
    },
    programador: {
      title: "¿Cómo cambia el trabajo de programador con la IA?",
      audience: "programador",
      summary: [
        "Las dos ocupaciones oficiales más cercanas a «programador» tienen una exposición estimada muy alta a la IA y reflejan un trabajo profundamente digital.",
        "Eso no implica el fin del oficio: desplaza valor desde escribir sintaxis manual hacia revisar, integrar, testear y entender producto.",
      ],
      scopeNote: "En la clasificación oficial, «programador» no está en una sola casilla. Esta ficha combina dos ocupaciones cercanas: 2713, Analistas, programadores y diseñadores web y multimedia, y 3820, Programadores informáticos. El salario y el empleo de referencia se reparten entre dos grupos TIC distintos (27 y 38), así que conviene leerla como una combinación de ambos.",
      referenceGroups: ["27", "38"],
      focusOccupations: ["2713", "3820"],
      interpretationNote: "La exposición alta se explica por el encaje directo entre programación, documentación y herramientas generativas. El cuello de botella pasa a ser supervisión y fiabilidad.",
      acceleratedTasks: [
        "Generación de código repetitivo, pruebas iniciales, documentación y reescrituras rutinarias de código.",
        "Búsqueda de errores, explicación de APIs y traducción entre lenguajes o frameworks.",
        "Prototipado rápido de componentes, scripts internos y utilidades de bajo riesgo.",
        "Producción de primeras versiones de consultas, integraciones y código auxiliar que luego se valida.",
      ],
      humanTasks: [
        "Definir arquitectura, límites del sistema y tradeoffs de rendimiento, seguridad o mantenibilidad.",
        "Entender producto, negocio y contexto técnico suficiente para saber qué no debe automatizarse.",
        "Validar que el código generado funciona en producción y no introduce deuda o fallos silenciosos.",
        "Orquestar dependencias, despliegues, observabilidad y responsabilidad técnica sobre sistemas reales.",
      ],
      learning: [
        "Trabajar con asistentes y agentes de código, con pruebas, evaluaciones y revisión rigurosa.",
        "Reforzar arquitectura, debugging, integración y capacidad de validar salidas automatizadas.",
        "Aprender a definir bien tareas, contexto y criterios de aceptación para delegar a herramientas de IA.",
        "Moverse más hacia producto, sistemas y supervisión que hacia mecanografía de código.",
      ],
    },
    administrativo: {
      title: "¿Cómo cambia el trabajo administrativo con la IA?",
      audience: "administrativo",
      summary: [
        "El trabajo administrativo sin atención al público es uno de los bloques con mayor exposición estimada del proyecto, porque combina registro, clasificación y documentación repetitiva. Con atención al público la exposición estimada también es alta, pero no exactamente por las mismas razones.",
        "La atención al público mantiene más fricción humana cuando hay excepciones, conflicto o necesidad de explicar un procedimiento en contexto.",
      ],
      scopeNote: "Esta ficha separa dos casos: administrativos sin atención al público (grupo 43, ocupación 4309) y con atención al público (grupo 45, ocupación 4500). El salario y el empleo son los de los grupos 43 y 45. Los contratos, los demandantes y las tareas son los de las ocupaciones 4309 y 4500.",
      referenceGroups: ["43", "45"],
      focusOccupations: ["4309", "4500"],
      interpretationNote: "Esta ficha no dice que la oficina desaparezca. Dice que cambia más deprisa que otros bloques porque gran parte de sus tareas ya son texto, formularios y reglas.",
      acceleratedTasks: [
        "Registro, clasificación, archivo y extracción de datos de documentos y formularios.",
        "Preparación de correspondencia ordinaria, resúmenes, respuestas base y documentación de soporte.",
        "Búsqueda interna de información, seguimiento de expedientes y resolución de consultas repetidas.",
        "Triado inicial de solicitudes y derivación automática según reglas o plantillas.",
      ],
      humanTasks: [
        "Gestión de casos excepcionales, incidencias y decisiones que salen del procedimiento estándar.",
        "Atención a personas cuando hay conflicto, vulnerabilidad o necesidad de explicar contexto.",
        "Coordinación con otros departamentos y cierre de procesos donde importa el criterio operativo.",
        "Responsabilidad final sobre calidad del dato, errores de tramitación y validación documental.",
      ],
      learning: [
        "Trabajar con herramientas de automatización documental y asistentes de flujo de trabajo.",
        "Reforzar control de calidad, validación y gestión de excepciones.",
        "Aprender CRM, BPM, automatización de procesos y revisión de datos asistida por IA.",
        "Moverse desde ejecutar trámite base hacia supervisar proceso, cliente y excepciones.",
      ],
    },
    profesor: {
      title: "¿Cómo cambia el trabajo de profesor con la IA?",
      audience: "profesor",
      summary: [
        "La exposición estimada de la enseñanza es moderada y cambia mucho según el nivel educativo: en primaria es más baja que en secundaria o en la universidad.",
        "La IA ayuda más en preparación, corrección, apoyo y generación de materiales que en sostener una clase real o acompañar a un grupo concreto.",
        "La parte humana sigue estando en adaptación pedagógica, gestión del aula, evaluación con criterio y relación continuada con estudiantes y familias.",
      ],
      scopeNote: "La palabra «profesor» cubre contextos distintos en la clasificación oficial. Esta ficha usa el grupo 22 como referencia general de empleo y salario, y detalla tres ocupaciones con bastante peso: universidad, secundaria y primaria.",
      referenceGroups: ["22"],
      focusOccupations: ["2240", "2230", "2210"],
      interpretationNote: "En educación no basta con decir «automatizable». Aquí el cambio se reparte entre preparación previa, evaluación y soporte, no solo entre presencia o ausencia de IA.",
      acceleratedTasks: [
        "Preparación de materiales, ejercicios, rúbricas y adaptaciones iniciales de contenidos.",
        "Corrección preliminar, feedback base y generación de ejemplos o recursos complementarios.",
        "Organización de unidades, cronogramas y documentación de clase.",
        "Apoyo tutorial repetitivo y respuesta a preguntas frecuentes fuera del aula.",
      ],
      humanTasks: [
        "Sostener el aula, gestionar conducta, motivación y ritmos distintos dentro del mismo grupo.",
        "Detectar comprensión real, problemas emocionales o necesidades especiales que no aparecen en una consulta a una IA.",
        "Evaluar con criterio, contexto y responsabilidad docente, especialmente en tareas complejas.",
        "Acompañar a estudiantes y familias cuando la dificultad no es solo cognitiva sino humana o social.",
      ],
      learning: [
        "Diseñar tareas y evaluaciones robustas en un contexto donde el alumnado ya usa IA.",
        "Usar herramientas generativas para preparar mejor, no para vaciar de criterio la docencia.",
        "Reforzar tutorización, acompañamiento y adaptación individual como valor diferencial.",
        "Aprender a auditar trabajos asistidos por IA y a integrar esa realidad en la metodología.",
      ],
    },
    medico: {
      title: "¿Cómo cambia el trabajo médico con la IA?",
      audience: "médico",
      summary: [
        "La exposición estimada del grupo sanitario es moderada, y médicos de familia y especialistas tienen tareas que la IA puede reconfigurar.",
        "La IA entra antes por documentación, apoyo al diagnóstico, cribado, búsqueda de evidencia y tareas de seguimiento estructurado.",
        "La exploración física, la relación clínica, los procedimientos y la responsabilidad final sobre decisiones médicas siguen siendo barreras fuertes.",
      ],
      scopeNote: "La clasificación oficial distingue dos ocupaciones: 2111, Médicos de familia, y 2112, Otros médicos especialistas. El salario y el empleo de referencia son los del grupo 21, Profesionales de la salud.",
      referenceGroups: ["21"],
      focusOccupations: ["2111", "2112"],
      interpretationNote: "En medicina conviene distinguir entre apoyo a decisión y sustitución. Esta ficha solo respalda lo primero con los datos de este proyecto.",
      acceleratedTasks: [
        "Documentación clínica, resumen de historia, codificación y apoyo a informes o derivaciones.",
        "Búsqueda rápida de evidencia, cribado inicial de síntomas y preparación de contextos para consulta.",
        "Priorización de casos y apoyo a decisiones repetitivas o protocolizadas bajo supervisión humana.",
        "Seguimiento estructurado de pacientes cuando el problema encaja en rutas clínicas conocidas.",
      ],
      humanTasks: [
        "Exploración física, interpretación clínica contextual y comunicación con paciente y familia.",
        "Decisiones con riesgo, incertidumbre o comorbilidad que no encajan en una plantilla limpia.",
        "Realización de procedimientos, coordinación asistencial y responsabilidad ética o legal final.",
        "Construcción de confianza, adherencia y relación clínica sostenida en el tiempo.",
      ],
      learning: [
        "Usar herramientas de documentación y apoyo clínico sin ceder juicio ni responsabilidad final.",
        "Reforzar lectura crítica de evidencia, validación y gobernanza del dato clínico.",
        "Aprender a integrar IA en consulta y seguimiento como capa de productividad, no como piloto automático.",
        "Distinguir entre automatización administrativa y decisión clínica propiamente dicha.",
      ],
    },
  };

  const ROOT_PUBLIC_URL = "https://iia-es.github.io/ia-espana/";
  const NEWSLETTER_ACTION = "https://1minuto.iia.es/api/v1/free?nojs=true";
  const NEWSLETTER_ARCHIVE = "https://1minuto.iia.es/archive";
  const REPO_URL = "https://github.com/iia-es/ia-espana";

  // Same bands as the homepage: "alta" is 6 or more, "baja" is 2 or less.
  const BAND_HIGH = 6;
  const BAND_LOW = 2;
  const VISIBLE_TASKS = 6;

  // Quality labels are part of the data contract and stay visible.
  const QUALITY_LABELS = {
    official: "Dato oficial",
    official_but_old: "Dato oficial antiguo",
    official_proxy: "Indicador oficial aproximado",
    derived: "Cálculo propio",
    llm: "Estimación con modelos de IA",
    llm_derived_from_4d: "Estimación con modelos de IA, agregada por grupo",
  };

  const main = document.getElementById("contenido");
  const mount = document.getElementById("ficha");
  const pageKey = main ? main.dataset.ficha : "";
  const config = PAGE_CONFIGS[pageKey];

  /* ---------- Formatting ---------- */
  const nfInteger = new Intl.NumberFormat("es-ES", { maximumFractionDigits: 0, useGrouping: "always" });
  const nfOneDecimal = new Intl.NumberFormat("es-ES", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const nfSigned = new Intl.NumberFormat("es-ES", {
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
    signDisplay: "exceptZero",
  });
  const nfCurrency = new Intl.NumberFormat("es-ES", {
    style: "currency",
    currency: "EUR",
    maximumFractionDigits: 0,
    useGrouping: "always",
  });

  const isNumber = (value) => typeof value === "number" && Number.isFinite(value);
  const formatInteger = (value) => (isNumber(value) ? nfInteger.format(Math.round(value)) : "Sin dato");
  const formatCurrency = (value) => (isNumber(value) ? nfCurrency.format(value) : "Sin dato");
  const formatPct = (value) => (isNumber(value) ? `${nfSigned.format(value)} %` : "Sin dato");
  const formatGroupScore = (value) => (isNumber(value) ? `${nfOneDecimal.format(value)} / 10` : "Sin dato");
  const formatOccupationScore = (value) => (isNumber(value) ? `${nfInteger.format(value)} / 10` : "Sin dato");

  function bandLabel(value) {
    if (!isNumber(value)) return "";
    if (value >= BAND_HIGH) return "Exposición alta";
    if (value <= BAND_LOW) return "Exposición baja";
    return "Exposición media";
  }

  function qualityLabel(quality) {
    return QUALITY_LABELS[quality] || "";
  }

  const MODEL_NAMES = {
    "claude-opus-5-5": "Claude Opus 5.5",
    "gpt-6.2-sol": "GPT-6.2 Sol",
    "gemini-4-neon": "Gemini 4 Neon",
  };
  const NUMBER_WORDS = { 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco" };

  function modelName(id) {
    if (!id) return "";
    if (MODEL_NAMES[id]) return MODEL_NAMES[id];
    if (id.includes("gemini-3.1-pro")) return "Gemini 3.1 Pro";
    return id;
  }

  function listNames(names) {
    return names.length < 2 ? names.join("") : `${names.slice(0, -1).join(", ")} y ${names[names.length - 1]}`;
  }

  // "Mediana de tres modelos de IA" when several models scored the occupation.
  function medianLabel(count) {
    return `Mediana de ${NUMBER_WORDS[count] || count} modelos de IA`;
  }

  // Where a score comes from: the median of several models, or one model.
  function modelEstimateLabel(id, models) {
    const names = (models || []).map(modelName).filter(Boolean);
    if (names.length > 1) return `${medianLabel(names.length)} (${listNames(names)})`;
    const name = names[0] || modelName(id);
    return name ? `Estimación de un modelo de IA (${name})` : QUALITY_LABELS.llm;
  }

  const modelsOf = (row) => Object.keys(row.ai_scores_by_model || {});

  // What each model scored, so the reader can see how far apart they are.
  function scoreLine(row) {
    const ids = modelsOf(row);
    if (ids.length < 2) {
      return `${modelEstimateLabel(row.ai_model)}. Confianza que declara el propio modelo: ${formatOccupationScore(row.ai_confidence)}.`;
    }
    const parts = ids.map((id) => `${modelName(id)}, ${nfInteger.format(row.ai_scores_by_model[id])}`);
    return `${medianLabel(ids.length)}: ${parts.join("; ")}.`;
  }

  function sourceLine(source, year, quality) {
    const parts = [year ? `${source}, ${year}` : source];
    const label = qualityLabel(quality);
    if (label) parts.push(label);
    return `${parts.join(". ")}.`;
  }

  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/"/g, "&quot;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function sum(values) {
    return values.reduce((total, value) => total + (isNumber(value) ? value : 0), 0);
  }

  function unique(list) {
    return Array.from(new Set(list));
  }

  // Official SEPE tasks come as lower-case clauses ending in ";".
  function cleanTask(task) {
    const text = String(task || "").trim().replace(/[;.]+$/, "");
    return text ? text.charAt(0).toUpperCase() + text.slice(1) : "";
  }

  function publicPageUrl() {
    return new URL(`${pageKey || ""}/`, ROOT_PUBLIC_URL).toString();
  }

  const EXTERNAL_ICON =
    '<svg class="icon-external" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false">' +
    '<path d="M6 3.5h6.5V10M12.5 3.5 4 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>' +
    "</svg>";

  function externalLink(label, href, className) {
    const cls = className ? ` class="${className}"` : "";
    return (
      `<a${cls} href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">` +
      `${escapeHtml(label)}${EXTERNAL_ICON}<span class="visually-hidden"> (enlace externo, se abre en otra pestaña)</span></a>`
    );
  }

  function listMarkup(items, className) {
    return `<ul class="${className}">${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`;
  }

  /* ---------- Sections ---------- */
  function heroFactsMarkup(focusRows) {
    const count = focusRows.length;
    const several = count > 1;
    const scores = focusRows.map((row) => row.ai_exposure).filter(isNumber);
    const min = Math.min(...scores);
    const max = Math.max(...scores);
    const scoreValue = !scores.length
      ? "Sin dato"
      : min === max
        ? formatOccupationScore(min)
        : `${nfInteger.format(min)}–${nfInteger.format(max)} / 10`;
    const estimate = modelEstimateLabel(focusRows[0].ai_model, modelsOf(focusRows[0]));
    const scoreNote = several
      ? `${estimate} para las ${count} ocupaciones de esta ficha.`
      : `${estimate} para la ocupación «${focusRows[0].label}». ${bandLabel(min)}.`;

    const years = unique(focusRows.map((row) => row.reference_year).filter(Boolean)).join("–");
    const sepeNote = sourceLine("SEPE", years, focusRows[0].quality);
    const sumNote = several ? ` Suma de las ${count} ocupaciones de esta ficha (${QUALITY_LABELS.derived.toLowerCase()}).` : "";

    return `
      <dl class="facts">
        <div class="fact">
          <dt>Exposición estimada a la IA</dt>
          <dd class="fact-value num">${escapeHtml(scoreValue)}</dd>
          <dd class="fact-note">${escapeHtml(scoreNote)}</dd>
        </div>
        <div class="fact">
          <dt>Contratos firmados en ${escapeHtml(years)}</dt>
          <dd class="fact-value num">${formatInteger(sum(focusRows.map((row) => row.contracts)))}</dd>
          <dd class="fact-note">${escapeHtml(sepeNote + sumNote)}</dd>
        </div>
        <div class="fact">
          <dt>Demandantes de empleo en ${escapeHtml(years)}</dt>
          <dd class="fact-value num">${formatInteger(sum(focusRows.map((row) => row.demandants)))}</dd>
          <dd class="fact-note">${escapeHtml(sepeNote + sumNote)}</dd>
        </div>
      </dl>
    `;
  }

  function occupationMarkup(row) {
    const tasks = (row.tasks || []).map(cleanTask).filter(Boolean);
    const firstTasks = tasks.slice(0, VISIBLE_TASKS);
    const moreTasks = tasks.slice(VISIBLE_TASKS);
    const examples = (row.included_examples || []).filter(Boolean);
    const author = modelName(row.ai_rationale_model);
    const sepeSource = sourceLine("SEPE", row.reference_year, row.quality);

    return `
      <article class="occupation" aria-labelledby="ocupacion-${escapeHtml(row.cno_4d)}">
        <div class="occupation-main">
          <h3 id="ocupacion-${escapeHtml(row.cno_4d)}">${escapeHtml(row.label)}</h3>
          <p class="code-line">Ocupación ${escapeHtml(row.cno_4d)} · Grupo ${escapeHtml(row.cno_2d)}</p>

          <p class="score">
            <span class="score-value num">${formatOccupationScore(row.ai_exposure)}</span>
            <span class="score-band">${escapeHtml(bandLabel(row.ai_exposure))}</span>
          </p>
          <p class="note">${escapeHtml(scoreLine(row))} Exposición no significa sustitución.</p>

          ${row.ai_rationale ? `
            <figure class="model-note">
              <figcaption>${author ? `Explicación generada por ${escapeHtml(author)}, uno de los modelos consultados` : "Explicación generada por el modelo de IA"}</figcaption>
              <blockquote>${escapeHtml(row.ai_rationale)}</blockquote>
            </figure>
          ` : ""}

          <p class="occupation-link"><a href="../#profesion-${escapeHtml(row.cno_4d)}">Ver esta ocupación en el buscador de la portada</a></p>
        </div>

        <div class="occupation-data">
          <dl class="stats">
            <div class="stat">
              <dt>Contratos</dt>
              <dd class="num">${formatInteger(row.contracts)}</dd>
            </div>
            <div class="stat">
              <dt>Variación anual de contratos</dt>
              <dd class="num">${formatPct(row.contracts_yoy_pct)}</dd>
            </div>
            <div class="stat">
              <dt>Demandantes de empleo</dt>
              <dd class="num">${formatInteger(row.demandants)}</dd>
            </div>
            <div class="stat">
              <dt>Paro registrado</dt>
              <dd class="num">${formatInteger(row.unemployed)}</dd>
            </div>
          </dl>
          <p class="note">${escapeHtml(sepeSource)}</p>
          ${row.url ? `<p class="data-link">${externalLink("Ver esta ocupación en el SEPE", row.url)}</p>` : ""}

          <h4>Tareas oficiales de la ocupación</h4>
          ${firstTasks.length ? listMarkup(firstTasks, "task-list") : '<p class="note">El SEPE no publica tareas para esta ocupación.</p>'}
          ${moreTasks.length ? `
            <details class="more-tasks">
              <summary>Ver las ${moreTasks.length} tareas restantes</summary>
              ${listMarkup(moreTasks, "task-list")}
            </details>
          ` : ""}
          ${firstTasks.length ? `<p class="note">Fuente: descripción oficial de la ocupación en el SEPE, ${escapeHtml(row.reference_year)}.</p>` : ""}

          ${examples.length ? `<p class="examples"><strong>Puestos que incluye:</strong> ${escapeHtml(examples.join(", "))}.</p>` : ""}
        </div>
      </article>
    `;
  }

  function groupMarkup(group) {
    const jobs = group.jobs_stock || {};
    const pay = group.pay || {};
    const exposure = group.ai_exposure || {};
    const estimate = modelEstimateLabel(exposure.model, exposure.models);
    const scored = exposure.children_scored;
    const origin = `${estimate.charAt(0).toLowerCase()}${estimate.slice(1)}`;
    // A group with one occupation has no average to explain.
    const scoreNote =
      scored === 1
        ? `Es la puntuación de la única ocupación del grupo: ${origin}.`
        : `Media de ${scored ? `las ${scored} ocupaciones` : "las ocupaciones"} del grupo, ponderada por contratos del SEPE (${QUALITY_LABELS.derived.toLowerCase()}). ` +
          `La puntuación de cada ocupación: ${origin}.`;
    const payNote =
      sourceLine("INE, Encuesta de Estructura Salarial", pay.reference_year, pay.quality) +
      (pay.mean_low_reliability ? " El INE lo marca como dato de baja fiabilidad." : "");

    return `
      <article class="group" aria-labelledby="grupo-${escapeHtml(group.id)}">
        <h3 id="grupo-${escapeHtml(group.id)}">${escapeHtml(group.short_label)}</h3>
        <p class="code-line">Grupo ${escapeHtml(group.id)}</p>
        <dl class="group-facts">
          <div class="fact">
            <dt>Personas ocupadas</dt>
            <dd class="fact-value num">${formatInteger(jobs.value)}</dd>
            <dd class="fact-note">${escapeHtml(sourceLine("INE, Censo de Población", jobs.reference_year, jobs.quality))}</dd>
          </div>
          <div class="fact">
            <dt>Salario bruto anual medio</dt>
            <dd class="fact-value num">${formatCurrency(pay.mean_annual_gross)}</dd>
            <dd class="fact-note">${escapeHtml(payNote)}</dd>
          </div>
          <div class="fact">
            <dt>Exposición estimada a la IA</dt>
            <dd class="fact-value num">${formatGroupScore(exposure.value)}</dd>
            <dd class="fact-note">${escapeHtml(bandLabel(exposure.value))}. ${escapeHtml(scoreNote)}</dd>
          </div>
        </dl>
        <p class="occupation-link"><a href="../#profesion-${escapeHtml(group.id)}">Ver este grupo en la portada</a></p>
      </article>
    `;
  }

  function newsletterMarkup() {
    const inputId = `${pageKey}-newsletter-email`;
    return `
      <section class="newsletter" aria-labelledby="newsletter-title">
        <div class="newsletter-copy">
          <h2 id="newsletter-title">1 Minuto de IA, el email diario del IIA</h2>
          <p>Si trabajas como <strong>${escapeHtml(config.audience)}</strong>, la pregunta útil no es solo qué puede automatizarse, sino qué cambia esta semana.</p>
        </div>
        <div class="newsletter-aside">
          <form class="newsletter-form" action="${NEWSLETTER_ACTION}" method="post">
            <input type="hidden" name="source" value="subscribe_page">
            <label for="${escapeHtml(inputId)}">Correo electrónico</label>
            <div class="newsletter-row">
              <input id="${escapeHtml(inputId)}" name="email" type="email" placeholder="tu@email.es" autocomplete="email" required>
              <button class="btn solid" type="submit">Suscribirme</button>
            </div>
            <p class="note">Al enviar se abre la página de 1 Minuto de IA (Substack) para confirmar el alta.</p>
          </form>
          <p class="newsletter-archive">${externalLink("Ver números anteriores", NEWSLETTER_ARCHIVE)}</p>
        </div>
      </section>
    `;
  }

  function renderPage(groups, focusRows) {
    const publicUrl = publicPageUrl();
    const [lead, ...rest] = config.summary;
    const sepeLinks = focusRows
      .filter((row) => row.url)
      .map((row) => `<li>${externalLink(`SEPE: ${row.cno_4d} ${row.label}`, row.url)}</li>`)
      .join("");

    mount.innerHTML = `
      <div class="ficha-content">
        <header class="hero">
          <h1>${escapeHtml(config.title)}</h1>
          <p class="lead">${escapeHtml(lead)}</p>
          ${rest.map((item) => `<p>${escapeHtml(item)}</p>`).join("")}
          ${heroFactsMarkup(focusRows)}
          <div class="actions">
            <button type="button" class="btn" data-copy-url>Copiar enlace</button>
            <a class="btn" href="../#buscar">Buscar otra profesión</a>
            <span class="copy-status" role="status" aria-live="polite" data-copy-status></span>
          </div>
        </header>

        <section class="section" aria-labelledby="ocupaciones-title">
          <h2 id="ocupaciones-title">${focusRows.length > 1 ? "Las ocupaciones oficiales de esta ficha" : "La ocupación oficial de esta ficha"}</h2>
          <p class="section-intro">Datos por ocupación concreta: contratos, demandantes y paro registrado del SEPE, las tareas oficiales y la estimación de exposición a la IA con la explicación que da uno de los modelos.</p>
          ${focusRows.map(occupationMarkup).join("")}
        </section>

        <section class="section" aria-labelledby="grupo-title">
          <h2 id="grupo-title">Empleo y salario del grupo</h2>
          <p class="section-intro">En este proyecto, el empleo y el salario del INE están disponibles por grupo de ocupaciones, no por profesión concreta. Sirven de contexto, pero no equivalen siempre a una especialidad exacta.</p>
          <div class="groups${groups.length > 1 ? " several" : ""}">
            ${groups.map(groupMarkup).join("")}
          </div>
        </section>

        <section class="section" aria-labelledby="lectura-title">
          <h2 id="lectura-title">Qué cambia antes y qué sigue siendo más humano</h2>
          <p class="section-intro">${escapeHtml(config.interpretationNote)}</p>
          <p class="note">Síntesis editorial del IIA, no un dato oficial.</p>
          <div class="reading">
            <div>
              <h3>Tareas que la IA puede acelerar</h3>
              ${listMarkup(config.acceleratedTasks, "text-list")}
            </div>
            <div>
              <h3>Tareas con barrera humana más clara</h3>
              ${listMarkup(config.humanTasks, "text-list")}
            </div>
          </div>
        </section>

        <section class="section" aria-labelledby="aprender-title">
          <h2 id="aprender-title">Qué conviene aprender</h2>
          <p class="section-intro">La mejor respuesta no es negar la IA, sino mover el valor del oficio.</p>
          ${listMarkup(config.learning, "text-list")}
        </section>

        <section class="section" aria-labelledby="fuentes-title">
          <h2 id="fuentes-title">De dónde sale cada dato</h2>
          <p class="section-intro">${escapeHtml(config.scopeNote)} Si falta un dato al nivel exacto, se indica en lugar de inventarlo.</p>
          <ul class="link-list">
            <li><a href="../#metodologia">Metodología del proyecto</a></li>
            <li><a href="../ocupaciones.csv" download>Datos de los 62 grupos (CSV)</a></li>
            <li><a href="../ocupaciones-detalle.csv" download>Datos de las 502 ocupaciones (CSV)</a></li>
            <li><a href="../#datos">Qué contiene cada archivo</a></li>
            ${sepeLinks}
            <li>${externalLink("Código y datos en GitHub", REPO_URL)}</li>
          </ul>
          <p class="note share-line">Enlace para compartir esta ficha: <a href="${escapeHtml(publicUrl)}">${escapeHtml(publicUrl)}</a></p>
        </section>

        ${newsletterMarkup()}
      </div>
    `;

    bindCopyButton();
  }

  /* ---------- Behaviour ---------- */
  async function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const helper = document.createElement("textarea");
    helper.value = text;
    helper.setAttribute("readonly", "");
    helper.className = "visually-hidden";
    document.body.appendChild(helper);
    helper.select();
    const copied = document.execCommand("copy");
    helper.remove();
    if (!copied) throw new Error("copy command rejected");
  }

  function bindCopyButton() {
    const button = mount.querySelector("[data-copy-url]");
    const status = mount.querySelector("[data-copy-status]");
    if (!button || !status) return;
    let timer = null;
    button.addEventListener("click", async () => {
      const url = publicPageUrl();
      try {
        await copyText(url);
        status.textContent = "Enlace copiado.";
      } catch (error) {
        status.textContent = `No se ha podido copiar. El enlace es ${url}`;
      }
      window.clearTimeout(timer);
      timer = window.setTimeout(() => {
        status.textContent = "";
      }, 6000);
    });
  }

  function showState(message, { retry = false, alert = false } = {}) {
    mount.innerHTML = `
      <div class="state" role="${alert ? "alert" : "status"}">
        <p>${escapeHtml(message)}</p>
        ${retry ? '<button type="button" class="btn" data-retry>Volver a intentarlo</button>' : ""}
      </div>
    `;
    const button = mount.querySelector("[data-retry]");
    if (button) button.addEventListener("click", loadPage);
  }

  async function fetchGroup(code) {
    const response = await fetch(`../grupos/${code}.json`);
    if (!response.ok) throw new Error(`grupos/${code}.json: ${response.status}`);
    return response.json();
  }

  async function loadPage() {
    if (!mount) return;
    if (!config) {
      showState("Esta ficha no existe. Puedes buscar la profesión en la portada.", { alert: true });
      return;
    }

    mount.setAttribute("aria-busy", "true");
    showState("Cargando los datos de la ficha…");

    try {
      const payloads = await Promise.all(config.referenceGroups.map(fetchGroup));
      const groups = payloads.map((payload) => payload.group).filter(Boolean);
      const occupations = new Map();
      payloads.forEach((payload) => {
        (payload.occupations || []).forEach((row) => occupations.set(row.cno_4d, row));
      });
      const focusRows = config.focusOccupations.map((code) => occupations.get(code)).filter(Boolean);

      if (groups.length !== config.referenceGroups.length || focusRows.length !== config.focusOccupations.length) {
        throw new Error("missing group or occupation in grupos/*.json");
      }
      renderPage(groups, focusRows);
    } catch (error) {
      console.error(error);
      showState(
        "No se han podido cargar los datos de esta ficha. Comprueba la conexión y vuelve a intentarlo; si sigue sin aparecer, escribe a prensa@iia.es.",
        { retry: true, alert: true }
      );
    } finally {
      mount.removeAttribute("aria-busy");
    }
  }

  loadPage();
})();
