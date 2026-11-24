import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import { Bell, BellOff, Compass, Flame, Lightbulb, RefreshCw, Wrench, X } from "lucide-react";

// Consejos prácticos de estudio y motivación, alineados con el cuaderno cuadriculado de DataPath.
// 100 % en cliente: estado de enfriamiento (cooldown) y silencio guardados en localStorage.

const MUTE_KEY = "datapath:tips:muted";
const LAST_KEY = "datapath:tips:last";
const INDEX_KEY = "datapath:tips:index";
const TIP_EVENT = "datapath:study-tip";

const COOLDOWN_MS = 40 * 60 * 1000; // mínimo 40 min entre avisos ocasionales
const STUCK_COOLDOWN_MS = 12 * 60 * 1000; // si te atascas en un ejercicio, puede ayudar antes

export const CATEGORIES = {
  estudio: { label: "Cómo estudiar", Icon: Lightbulb },
  bloqueo: { label: "Si te atascas", Icon: Wrench },
  motivacion: { label: "Motivación", Icon: Flame },
  mentalidad: { label: "Mentalidad", Icon: Compass },
};

export const TIPS = [
  // Cómo estudiar (12)
  { category: "estudio", text: "Al terminar una sección, cierra los ojos 30 segundos e intenta explicar la idea central con tus propias palabras. Ese esfuerzo fija mucho más que releer." },
  { category: "estudio", text: "Toma apuntes en la pestaña Apuntes como si le explicaras el tema a tu yo de hace un mes, no copiando frases de la teoría." },
  { category: "estudio", text: "Estudiar 2 horas sin notificaciones rinde más que 5 horas saltando entre pestañas y el móvil." },
  { category: "estudio", text: "Si un concepto te cuesta, busca un ejemplo mínimo con 3 datos y síguelo a mano antes de escribir una sola línea de código." },
  { category: "estudio", text: "Antes de ver la pista de un ejercicio, intenta formular en una frase qué debería devolver tu función y qué paso exacto no sabes cómo expresar." },
  { category: "estudio", text: "Repasar 15 minutos en la sección Repaso al inicio de tu sesión recupera lo que estás a punto de olvidar y multiplica la retención." },
  { category: "estudio", text: "No pases al siguiente tema por terminar rápido: resolver los ejercicios con fricción es donde realmente construyes el criterio." },
  { category: "estudio", text: "Después de acertar un ejercicio, pregúntate: ¿qué pasaría si la entrada estuviera vacía o trajera un valor raro? Así entrenas mente de producción." },
  { category: "estudio", text: "Alternar teoría (30 min) con práctica activa (30 min) evita la fatiga lectora y mantiene el cerebro despierto." },
  { category: "estudio", text: "Cuando un capítulo tiene fórmulas o métricas (como RRF, softmax o NRR), prueba a cambiar un número y predecir si el resultado sube o baja." },
  { category: "estudio", text: "El descanso del temporizador es parte del aprendizaje: el cerebro consolida memoria mientras te alejas de la pantalla, no mientras revisas redes." },
  { category: "estudio", text: "Si hoy estás muy cansado, dedica la sesión a repasar ejercicios anteriores o vocabulario de inglés en lugar de forzar un tema nuevo pesado." },

  // Si te atascas (9)
  { category: "bloqueo", text: "Cuando un bug no tiene sentido, traza el caso más pequeño a mano (2 o 3 elementos). En dos minutos verás lo que diez ejecuciones al azar esconden." },
  { category: "bloqueo", text: "Lee el traceback de abajo hacia arriba: la última línea te dice qué falló y las anteriores te muestran exactamente dónde." },
  { category: "bloqueo", text: "Si llevas 20 minutos dando vueltas al mismo error, levántate 3 minutos a tomar agua. Tu cabeza sigue procesando el problema en segundo plano." },
  { category: "bloqueo", text: "Divide el problema en dos funciones más pequeñas y prueba cada una con print(). Aislar la mitad que falla resuelve el 80 % de los bloqueos." },
  { category: "bloqueo", text: "Comprueba tus suposiciones más obvias: el tipo de dato, si el índice empieza en 0 o 1, y si tu función realmente tiene un return." },
  { category: "bloqueo", text: "Equivocarte 3 veces en un ejercicio no significa que seas lento: es exactamente la señal de que estás entrenando en tu zona de crecimiento." },
  { category: "bloqueo", text: "Antes de cambiar tres cosas a la vez, cambia una sola y observa qué cambió en el resultado. Depurar es hacer experimentos controlados." },
  { category: "bloqueo", text: "Si una prueba falla con un mensaje de error, cópialo mentalmente como pista: te está diciendo exactamente qué caso borde no cubriste." },
  { category: "bloqueo", text: "No memorices sintaxis de memoria: entiende qué problema resuelve cada patrón y consulta la estructura exacta cuando la necesites." },

  // Motivación (11)
  { category: "motivacion", text: "Si hoy no tienes ganas de estudiar, negocia contigo un solo bloque de 15 minutos. Casi siempre lo difícil es empezar, no continuar." },
  { category: "motivacion", text: "La constancia vence siempre a las maratones: 3 horas sólidas todos los días construyen una carrera; 12 horas un lunes y abandono el jueves no." },
  { category: "motivacion", text: "No te compares con tu versión de ayer en un mal día; compárate con lo que sabías hace 4 semanas. El progreso real se nota a escala de mes." },
  { category: "motivacion", text: "Los días en que estudias sin ganas valen el doble: son los que convierten el estudio en hábito y dejan de depender del estado de ánimo." },
  { category: "motivacion", text: "No intentes compensar un día perdido haciendo el doble hoy. Vuelve a tu ritmo normal con un solo bloque y protege la energía de mañana." },
  { category: "motivacion", text: "Cada ejercicio que resuelves sin copiar es un ladrillo que nadie te puede quitar. La IA acelera al que entiende; tú estás construyendo esa base." },
  { category: "motivacion", text: "Cuando el temario se vea largo, no mires las 500 horas: mira solo el tema de hoy y el siguiente cuadro que vas a pintar de verde." },
  { category: "motivacion", text: "Sentir que todavía te falta mucho no es señal de fracaso: significa que tu estándar técnico subió y ahora ves detalles que antes ni existían." },
  { category: "motivacion", text: "Protege tu día de descanso semanal sin culpa. Un cerebro descansado resuelve en una hora lo que uno agotado no saca en toda la tarde." },
  { category: "motivacion", text: "Celebra los avances concretos: tu primer grafo de estado, tu primer RAG con citas, tu primer caso real. Cada hito te acerca al mercado." },
  { category: "motivacion", text: "Estudiar a tiempo completo es un trabajo real: respeta tu hora de inicio, tus descansos y también tu hora de cierre al final del día." },

  // Mentalidad de ingeniero (8)
  { category: "mentalidad", text: "Construir un proyecto pequeño y desplegarlo enseña diez veces más que ver cinco cursos seguidos sin tocar código." },
  { category: "mentalidad", text: "En ingeniería de IA, cualquiera arma una demo en una tarde; tu diferencial está en medir, depurar y hacer que aguante usuarios reales." },
  { category: "mentalidad", text: "No esperes a 'saberlo todo' para empezar a mostrar proyectos o hablar con clientes: nadie lo sabe todo, se aprende construyendo y entregando." },
  { category: "mentalidad", text: "El síndrome del impostor les pasa incluso a ingenieros senior. La cura no es saberlo todo, sino confiar en tu método para averiguarlo." },
  { category: "mentalidad", text: "Un buen ingeniero no es el que escribe código sin errores a la primera, sino el que tiene pruebas, trazas y calma para encontrarlos rápido." },
  { category: "mentalidad", text: "Cuando uses IA como apoyo en tus proyectos, exige entender cada bloque antes de aceptarlo. Tu valor está en el criterio, no en teclear rápido." },
  { category: "mentalidad", text: "Documentar en un README qué falló y cómo lo mediste vale más en una entrevista que diez proyectos genéricos sin contexto." },
  { category: "mentalidad", text: "Aprender inglés y ventas técnicas junto a IA te coloca en un grupo diminuto de profesionales que entienden código, negocio y cliente." },
];

export function tipsMuted() {
  try {
    return localStorage.getItem(MUTE_KEY) === "1";
  } catch (_) {
    return false;
  }
}

export function setTipsMuted(muted) {
  try {
    localStorage.setItem(MUTE_KEY, muted ? "1" : "0");
  } catch (_) {
    /* sin almacenamiento */
  }
}

function todaySeed() {
  const d = new Date();
  return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate();
}

export function getDailyTip(offset = 0) {
  const idx = (todaySeed() + offset) % TIPS.length;
  return TIPS[(idx + TIPS.length) % TIPS.length];
}

function pickFromCategories(cats) {
  const pool = TIPS.filter((t) => cats.includes(t.category));
  let cursor = 0;
  try {
    cursor = Number(localStorage.getItem(INDEX_KEY) || "0") + 1;
    localStorage.setItem(INDEX_KEY, String(cursor));
  } catch (_) {
    cursor = Math.floor(Math.random() * pool.length);
  }
  return pool[cursor % pool.length];
}

// Dispara un consejo flotante ocasional según el momento del estudio (respetando cooldown y preferencia de silencio).
export function triggerStudyTip(context = "periodic") {
  if (tipsMuted()) return;
  const now = Date.now();
  const minGap = context === "stuck" ? STUCK_COOLDOWN_MS : COOLDOWN_MS;
  try {
    const last = Number(localStorage.getItem(LAST_KEY) || "0");
    if (now - last < minGap) return;
    localStorage.setItem(LAST_KEY, String(now));
  } catch (_) {
    /* sin almacenamiento */
  }

  let tip;
  if (context === "stuck") {
    tip = pickFromCategories(["bloqueo"]);
  } else if (context === "comeback") {
    tip = {
      category: "motivacion",
      text: "No intentes recuperar días perdidos de golpe: haz un solo bloque corto ahora para volver a encender el ritmo.",
    };
  } else if (context === "block_done" || context === "topic_done") {
    tip = pickFromCategories(["estudio", "mentalidad"]);
  } else {
    tip = pickFromCategories(["estudio", "motivacion", "mentalidad"]);
  }

  window.dispatchEvent(new CustomEvent(TIP_EVENT, { detail: tip }));
}

// ---------------------------------------------------------------------------
// Tarjeta diaria en el Panel (Dashboard)
// ---------------------------------------------------------------------------

export function StudyTipCard() {
  const [offset, setOffset] = useState(0);
  const [muted, setMuted] = useState(tipsMuted);
  const tip = getDailyTip(offset);
  const meta = CATEGORIES[tip.category] || CATEGORIES.estudio;
  const Icon = meta.Icon;

  function toggleMute() {
    const next = !muted;
    setMuted(next);
    setTipsMuted(next);
  }

  return (
    <aside className="tip-card" aria-label="Consejo de estudio del día">
      <div className="tip-head">
        <span className="tip-badge">
          <Icon size={15} aria-hidden="true" />
          <span>Nota del cuaderno · {meta.label}</span>
        </span>
        <div className="tip-actions">
          <button
            type="button"
            className="btn ghost small"
            onClick={() => setOffset((n) => n + 1)}
            title="Ver otro consejo"
          >
            <RefreshCw size={13} aria-hidden="true" /> Otro
          </button>
          <button
            type="button"
            className="btn ghost small"
            onClick={toggleMute}
            title={muted ? "Activar avisos ocasionales mientras estudias" : "Pausar avisos ocasionales"}
          >
            {muted ? <BellOff size={13} aria-hidden="true" /> : <Bell size={13} aria-hidden="true" />}
            <span>{muted ? "Avisos pausados" : "Avisos activos"}</span>
          </button>
        </div>
      </div>
      <p className="tip-text">{tip.text}</p>
    </aside>
  );
}

// ---------------------------------------------------------------------------
// Aviso flotante ocasional (esquina inferior izquierda, descartable)
// ---------------------------------------------------------------------------

export function StudyTipToast() {
  const { pathname } = useLocation();
  const [tip, setTip] = useState(null);

  useEffect(() => {
    let hideId;
    function onTip(e) {
      setTip(e.detail);
      clearTimeout(hideId);
      hideId = setTimeout(() => setTip(null), 11000);
    }
    window.addEventListener(TIP_EVENT, onTip);
    return () => {
      window.removeEventListener(TIP_EVENT, onTip);
      clearTimeout(hideId);
    };
  }, []);

  // Chequeo suave al cambiar de página (solo dispara si pasaron >= 40 min desde el último aviso).
  useEffect(() => {
    if (pathname === "/") return undefined; // En el panel ya está la tarjeta fija
    const id = setTimeout(() => triggerStudyTip("periodic"), 4500);
    return () => clearTimeout(id);
  }, [pathname]);

  if (!tip) return null;
  const meta = CATEGORIES[tip.category] || CATEGORIES.estudio;
  const Icon = meta.Icon;

  function silence() {
    setTipsMuted(true);
    setTip(null);
  }

  return (
    <aside className="tip-toast" role="status" aria-live="polite">
      <div className="tip-toast-head">
        <span className="tip-badge">
          <Icon size={14} aria-hidden="true" />
          <span>{meta.label}</span>
        </span>
        <button type="button" className="tip-close" onClick={() => setTip(null)} aria-label="Cerrar consejo">
          <X size={15} aria-hidden="true" />
        </button>
      </div>
      <p>{tip.text}</p>
      <div className="tip-toast-foot">
        <button type="button" className="tip-mute-link" onClick={silence}>
          Pausar avisos ocasionales
        </button>
      </div>
    </aside>
  );
}
