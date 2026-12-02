"use strict";

/*
 * Interfaz del registro de progreso.
 *
 * Las listas de personajes, armas, mapas y dificultades NO están aquí: llegan
 * desde Python (config.py) en forma de árbol al llamar a obtener_estado().
 */

const estado = {
  total: 0,
  completadas: new Set(),
  clavesPorPersonaje: new Map(),
  detallesPersonaje: new Map(),
  deseos: new Map(),
  cola: Promise.resolve(),
};

const elementos = {};
let modalReinicio = null;

document.addEventListener("DOMContentLoaded", iniciar);

async function iniciar() {
  elementos.textoProgreso = document.getElementById("texto-progreso");
  elementos.barra = document.getElementById("barra-progreso");
  elementos.contenedorBarra = document.getElementById("contenedor-barra");
  elementos.lista = document.getElementById("lista");
  elementos.zonaAvisos = document.getElementById("zona-avisos");
  elementos.botonExpandir = document.getElementById("btn-expandir");
  elementos.botonReiniciar = document.getElementById("btn-reiniciar");
  elementos.botonConfirmarReinicio = document.getElementById("btn-confirmar-reinicio");

  configurarBotones();

  const apiDisponible = await esperarApi();
  if (!apiDisponible) {
    mostrarErrorDeConexion();
    return;
  }

  try {
    const datos = await window.pywebview.api.obtener_estado();
    mostrarEstadoInicial(datos);
  } catch (error) {
    mostrarErrorDeConexion();
  }
}

/* --------------------------------------------------------------- Conexión */

function esperarApi() {
  return new Promise((resolver) => {
    if (window.pywebview && window.pywebview.api) {
      resolver(true);
      return;
    }

    let intervalo = null;
    let terminado = false;
    const inicio = Date.now();

    const finalizar = (disponible) => {
      if (terminado) {
        return;
      }
      terminado = true;
      window.removeEventListener("pywebviewready", alListo);
      if (intervalo !== null) {
        clearInterval(intervalo);
      }
      resolver(disponible);
    };

    const alListo = () => finalizar(true);

    window.addEventListener("pywebviewready", alListo);
    intervalo = setInterval(() => {
      if (window.pywebview && window.pywebview.api) {
        finalizar(true);
      } else if (Date.now() - inicio > 10000) {
        finalizar(false);
      }
    }, 100);
  });
}

function mostrarErrorDeConexion() {
  const cargando = document.getElementById("cargando");
  if (cargando) {
    cargando.remove();
  }

  mostrarAviso(
    "No se pudo conectar con la aplicación. Cierra esta ventana y vuelve a abrirla " +
      "con «python app.py». Si el problema continúa, revisa el README.",
    "danger"
  );
  elementos.textoProgreso.textContent = "No se pudo cargar el progreso";
}

/* --------------------------------------------------------- Estado inicial */

function mostrarEstadoInicial(datos) {
  estado.total = Number(datos.total) || 0;
  estado.completadas = new Set(datos.claves_completadas || []);
  estado.deseos.clear();

  renderizarLista(datos.arbol || []);
  actualizarTodosLosContadores();
  actualizarCabecera();

  const cargando = document.getElementById("cargando");
  if (cargando) {
    cargando.remove();
  }

  (datos.avisos || []).forEach((aviso) => {
    mostrarAviso(aviso.mensaje, aviso.tipo);
  });
}

function renderizarLista(arbol) {
  const partes = [];

  arbol.forEach((personaje) => {
    const claves = [];
    const seccionesArma = personaje.armas.map((arma) => {
      const bloquesMapa = arma.mapas
        .map((mapa) => {
          const filas = mapa.dificultades
            .map((dificultad) => {
              const clave = [personaje.personaje, arma.arma, mapa.mapa, dificultad].join(
                "|"
              );
              claves.push(clave);

              const completada = estado.completadas.has(clave);
              const nombreCompleto = `${personaje.personaje} · ${arma.arma} · ${mapa.mapa} · Dificultad ${dificultad}`;

              return `
                <label class="fila-combinacion${completada ? " completada" : ""}" title="${escapar(nombreCompleto)}">
                  <input
                    class="form-check-input casilla"
                    type="checkbox"
                    data-clave="${escapar(clave)}"
                    aria-label="${escapar(nombreCompleto)}"
                    ${completada ? "checked" : ""}
                  />
                  <span class="texto-dificultad">Dificultad <strong>${escapar(dificultad)}</strong></span>
                  <span class="etiqueta-mapa">${escapar(mapa.mapa)}</span>
                </label>`;
            })
            .join("");

          return `
            <section class="bloque-mapa">
              <h4 class="titulo-mapa">${escapar(mapa.mapa)}</h4>
              <div class="rejilla-combinaciones">${filas}</div>
            </section>`;
        })
        .join("");

      return `
        <section class="bloque-arma">
          <h3 class="titulo-arma">${escapar(arma.arma)}</h3>
          ${bloquesMapa}
        </section>`;
    });

    estado.clavesPorPersonaje.set(personaje.personaje, claves);

    partes.push(`
      <details class="grupo-personaje" data-personaje="${escapar(personaje.personaje)}">
        <summary>
          <span class="nombre-personaje">${escapar(personaje.personaje)}</span>
          <span class="avance-grupo">
            <span class="texto-avance">0 de ${formatearNumero(claves.length)}</span>
            <span class="barra-mini" aria-hidden="true">
              <span class="barra-mini-relleno"></span>
            </span>
          </span>
        </summary>
        <div class="contenido-grupo">${seccionesArma.join("")}</div>
      </details>`);
  });

  elementos.lista.innerHTML = partes.join("");

  estado.detallesPersonaje.clear();
  elementos.lista.querySelectorAll("details.grupo-personaje").forEach((detalle) => {
    estado.detallesPersonaje.set(detalle.dataset.personaje, detalle);
  });

  actualizarBotonExpandir();
}

/* -------------------------------------------------------------- Interacción */

function configurarBotones() {
  elementos.lista.addEventListener("change", alCambiarCasilla);
  elementos.lista.addEventListener("toggle", actualizarBotonExpandir, true);

  elementos.botonExpandir.addEventListener("click", () => {
    const detalles = Array.from(
      document.querySelectorAll("details.grupo-personaje")
    );
    const todosAbiertos = detalles.length > 0 && detalles.every((detalle) => detalle.open);
    detalles.forEach((detalle) => {
      detalle.open = !todosAbiertos;
    });
    actualizarBotonExpandir();
  });

  const elementoModal = document.getElementById("modal-reinicio");
  if (window.bootstrap && window.bootstrap.Modal) {
    modalReinicio = new window.bootstrap.Modal(elementoModal);
  }

  elementos.botonReiniciar.addEventListener("click", () => {
    if (modalReinicio) {
      modalReinicio.show();
    } else if (
      window.confirm(
        "¿Borrar todo el progreso? Esta acción no se puede deshacer."
      )
    ) {
      reiniciarProgreso();
    }
  });

  elementos.botonConfirmarReinicio.addEventListener("click", reiniciarProgreso);
}

function actualizarBotonExpandir() {
  if (!elementos.botonExpandir) {
    return;
  }
  const detalles = Array.from(document.querySelectorAll("details.grupo-personaje"));
  const todosAbiertos = detalles.length > 0 && detalles.every((detalle) => detalle.open);
  elementos.botonExpandir.textContent = todosAbiertos ? "Contraer todo" : "Expandir todo";
}

function alCambiarCasilla(evento) {
  const casilla = evento.target.closest("input.casilla");
  if (!casilla) {
    return;
  }

  const clave = casilla.dataset.clave;
  const completada = casilla.checked;
  const detalle = casilla.closest("details.grupo-personaje");
  const personaje = detalle ? detalle.dataset.personaje : null;

  estado.deseos.set(clave, completada);
  if (completada) {
    estado.completadas.add(clave);
  } else {
    estado.completadas.delete(clave);
  }

  marcarVisualmente(casilla, completada);
  actualizarContadorPersonaje(personaje);
  actualizarCabecera();
  encolarGuardado(clave, completada, casilla, personaje);
}

function marcarVisualmente(casilla, completada) {
  casilla.checked = completada;
  const fila = casilla.closest(".fila-combinacion");
  if (fila) {
    fila.classList.toggle("completada", completada);
  }
}

function encolarGuardado(clave, completada, casilla, personaje) {
  estado.cola = estado.cola.then(async () => {
    try {
      const respuesta = await window.pywebview.api.marcar(clave, completada);
      if (!respuesta || respuesta.ok !== true) {
        manejarFalloDeGuardado(
          clave,
          completada,
          casilla,
          personaje,
          respuesta ? respuesta.error : null
        );
        return;
      }

      ocultarAvisoGuardado();
      actualizarCabecera(respuesta);
    } catch (error) {
      manejarFalloDeGuardado(clave, completada, casilla, personaje, null);
    }
  });
}

function manejarFalloDeGuardado(clave, completada, casilla, personaje, mensaje) {
  // Solo revertimos si el usuario no volvió a cambiar esta misma casilla.
  if (estado.deseos.get(clave) === completada) {
    const nuevoEstado = !completada;
    estado.deseos.set(clave, nuevoEstado);

    if (nuevoEstado) {
      estado.completadas.add(clave);
    } else {
      estado.completadas.delete(clave);
    }

    marcarVisualmente(casilla, nuevoEstado);
    actualizarContadorPersonaje(personaje);
    actualizarCabecera();
  }

  mostrarAvisoGuardado(
    mensaje || "No se pudo guardar el cambio. Revisa los permisos de la carpeta."
  );
}

/* ------------------------------------------------------------------ Resumen */

function actualizarCabecera(respuesta = null) {
  if (respuesta && Number.isFinite(respuesta.total)) {
    estado.total = respuesta.total;
  }

  const total = estado.total;
  const completadas = estado.completadas.size;
  const coincideRespuesta =
    respuesta &&
    Number.isFinite(respuesta.completadas) &&
    Number(respuesta.completadas) === completadas;

  const porcentaje =
    coincideRespuesta && Number.isFinite(respuesta.porcentaje)
      ? Number(respuesta.porcentaje)
      : total > 0
        ? (completadas * 100) / total
        : 0;

  const texto =
    coincideRespuesta && typeof respuesta.resumen_texto === "string"
      ? respuesta.resumen_texto
      : `${formatearNumero(completadas)} de ${formatearNumero(total)}` +
        ` — ${formatearPorcentaje(porcentaje, completadas, total)}`;

  elementos.textoProgreso.textContent = texto;
  elementos.barra.style.width = `${porcentaje}%`;
  elementos.contenedorBarra.setAttribute("aria-valuenow", String(porcentaje));
  elementos.contenedorBarra.setAttribute("aria-valuetext", texto);
}

function actualizarContadorPersonaje(personaje) {
  if (!personaje) {
    return;
  }

  const detalle = estado.detallesPersonaje.get(personaje);
  const claves = estado.clavesPorPersonaje.get(personaje);
  if (!detalle || !claves) {
    return;
  }

  const completadas = claves.reduce(
    (total, clave) => total + (estado.completadas.has(clave) ? 1 : 0),
    0
  );

  const texto = detalle.querySelector(".texto-avance");
  const relleno = detalle.querySelector(".barra-mini-relleno");
  if (texto) {
    texto.textContent = `${formatearNumero(completadas)} de ${formatearNumero(
      claves.length
    )}`;
  }
  if (relleno) {
    relleno.style.width = claves.length > 0 ? `${(completadas * 100) / claves.length}%` : "0";
  }
}

function actualizarTodosLosContadores() {
  estado.clavesPorPersonaje.forEach((_claves, personaje) => {
    actualizarContadorPersonaje(personaje);
  });
}

/* ------------------------------------------------------------- Reiniciar */

async function reiniciarProgreso() {
  if (!window.pywebview || !window.pywebview.api) {
    return;
  }

  elementos.botonConfirmarReinicio.disabled = true;

  try {
    // Esperamos los guardados pendientes para que no vuelvan a escribir después.
    await estado.cola;
    const respuesta = await window.pywebview.api.reiniciar();

    if (!respuesta || respuesta.ok !== true) {
      mostrarAvisoGuardado(
        (respuesta && respuesta.error) || "No se pudo borrar el progreso."
      );
      return;
    }

    estado.completadas.clear();
    estado.deseos.clear();
    document.querySelectorAll("input.casilla").forEach((casilla) => {
      marcarVisualmente(casilla, false);
    });

    actualizarTodosLosContadores();
    actualizarCabecera(respuesta);
    ocultarAvisoGuardado();

    if (modalReinicio) {
      modalReinicio.hide();
    }

    mostrarAviso("Se borró todo el progreso. Puedes empezar de nuevo.", "success", true);
  } catch (error) {
    mostrarAvisoGuardado("No se pudo borrar el progreso. Inténtalo de nuevo.");
  } finally {
    elementos.botonConfirmarReinicio.disabled = false;
  }
}

/* ----------------------------------------------------------------- Avisos */

function mostrarAviso(mensaje, tipo, autoCerrar = false) {
  const tipoBootstrap =
    tipo === "error" ? "danger" : tipo === "aviso" ? "warning" : tipo || "info";

  const alerta = document.createElement("div");
  alerta.className = `alert alert-${tipoBootstrap} alert-dismissible`;
  alerta.setAttribute("role", tipoBootstrap === "danger" ? "alert" : "status");

  const texto = document.createElement("span");
  texto.textContent = mensaje;
  alerta.appendChild(texto);

  const cerrar = document.createElement("button");
  cerrar.type = "button";
  cerrar.className = "btn-close";
  cerrar.setAttribute("aria-label", "Cerrar aviso");
  cerrar.addEventListener("click", () => alerta.remove());
  alerta.appendChild(cerrar);

  elementos.zonaAvisos.appendChild(alerta);

  if (autoCerrar) {
    window.setTimeout(() => alerta.remove(), 5000);
  }
}

function mostrarAvisoGuardado(mensaje) {
  let alerta = document.getElementById("aviso-guardado");

  if (!alerta) {
    alerta = document.createElement("div");
    alerta.id = "aviso-guardado";
    alerta.className = "alert alert-danger";
    alerta.setAttribute("role", "alert");

    const fila = document.createElement("div");
    fila.className = "d-flex flex-wrap align-items-center gap-2";

    const texto = document.createElement("span");
    texto.className = "flex-grow-1";
    texto.dataset.mensaje = "";

    const boton = document.createElement("button");
    boton.type = "button";
    boton.className = "btn btn-outline-danger";
    boton.textContent = "Reintentar guardado";
    boton.addEventListener("click", () => reintentarGuardado(boton, texto));

    fila.appendChild(texto);
    fila.appendChild(boton);
    alerta.appendChild(fila);
    elementos.zonaAvisos.prepend(alerta);
  }

  const texto = alerta.querySelector("[data-mensaje]");
  if (texto) {
    texto.textContent = mensaje;
  }
}

function ocultarAvisoGuardado() {
  const alerta = document.getElementById("aviso-guardado");
  if (alerta) {
    alerta.remove();
  }
}

async function reintentarGuardado(boton, texto) {
  boton.disabled = true;
  try {
    const respuesta = await window.pywebview.api.reintentar_guardado();
    if (respuesta && respuesta.ok === true) {
      ocultarAvisoGuardado();
      actualizarCabecera(respuesta);
      mostrarAviso("Progreso guardado correctamente.", "success", true);
    } else {
      texto.textContent =
        (respuesta && respuesta.error) || "No se pudo guardar. Inténtalo de nuevo.";
    }
  } catch (error) {
    texto.textContent = "No se pudo guardar. Inténtalo de nuevo.";
  } finally {
    boton.disabled = false;
  }
}

/* --------------------------------------------------------------- Utilidades */

function formatearNumero(valor) {
  return String(valor).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
}

function formatearPorcentaje(valor, completadas, total) {
  let texto = Number(valor).toFixed(1);
  if (texto.endsWith(".0")) {
    texto = texto.slice(0, -2);
  }

  const resultado = `${texto.replace(".", ",")} %`;
  if (completadas > 0 && completadas < total) {
    if (Number(valor) === 0) {
      return "< 0,1 %";
    }
    if (Number(valor) >= 100) {
      return "> 99,9 %";
    }
  }
  return resultado;
}

function escapar(valor) {
  return String(valor)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}
