"""Prevalidación con respaldo de reglas y adaptador de Gemini con cliente simulado (US3)."""

import base64
import json
import threading
from datetime import UTC, date, datetime
from decimal import Decimal
from types import SimpleNamespace

import pytest

from rescate.compliance_traceability.adapters.ia.gemini import (
    ConCortocircuito,
    ExtractorEtiquetasGemini,
    interpretar_respuesta,
)
from rescate.compliance_traceability.adapters.persistence.prevalidaciones import (
    RepositorioPrevalidacionesEnMemoria,
    prevalidacion_a_dict,
    prevalidacion_desde_dict,
)
from rescate.compliance_traceability.application.prevalidacion import (
    Imagen,
    ServicioPrevalidacion,
)
from rescate.compliance_traceability.application.puertos import (
    IADeshabilitada,
    IAErrorProveedor,
    IASalidaInvalida,
    IATiempoAgotado,
)
from rescate.compliance_traceability.domain.prevalidacion import (
    DatosExtraidos,
    Estado,
    LoteDeclarado,
    Modo,
    MotivoDegradacion,
    TipoFecha,
)
from rescate.shared.contratos.autorizacion import Actor, Perfil
from rescate.shared.errores import NoAutorizado, NoEncontrado
from rescate.shared.fakes import AutorizacionFake
from rescate.shared.uow import AlmacenEnMemoria, UnidadDeTrabajoEnMemoria

AHORA = datetime(2026, 12, 6, 20, 0, tzinfo=UTC)
DONANTE = Actor("u-pan", "panaderia", Perfil.DONANTE)
IMAGEN = Imagen(b"\x89PNG...", "image/png")
LOTE = LoteDeclarado(
    categoria="CAT-01",
    descripcion="Pan tajado",
    cantidad=Decimal("20"),
    unidad="paquete",
    fecha_limite=date(2026, 12, 20),
    tipo_fecha=TipoFecha.DURACION_MINIMA,
)


class ExtractorSimulado:
    modelo = "simulado"
    version_prompt = "prueba"

    def __init__(self, resultado=None, falla=None):
        self.resultado, self.falla, self.llamadas = resultado, falla, 0

    def extraer(self, imagen, mime):
        self.llamadas += 1
        if self.falla:
            raise self.falla
        return self.resultado


def sistema(extractor=None):
    almacen = AlmacenEnMemoria()
    repo = RepositorioPrevalidacionesEnMemoria()
    servicio = ServicioPrevalidacion(
        lambda: UnidadDeTrabajoEnMemoria(almacen),
        repo,
        AutorizacionFake(),
        lambda: AHORA,
        extractor,
    )
    return servicio, repo, almacen


def assert_nunca_aprueba_ni_rechaza(prevalidacion):
    """@RF-CUM-04 @ESC-CUM-10 (I-PRE-1): no existe un estado aprobado ni rechazado."""
    # Se revisan estados y claves, no los mensajes: R-PRE-1 informa que DON rechazará la
    # publicación, y eso no es un estado de la prevalidación.
    assert {e.value for e in Estado} == {"Completada", "Degradada"}
    forma = prevalidacion_a_dict(prevalidacion)

    def claves(valor):
        if isinstance(valor, dict):
            for clave, interno in valor.items():
                yield clave.lower()
                yield from claves(interno)
        elif isinstance(valor, list):
            for interno in valor:
                yield from claves(interno)

    assert not [c for c in claves(forma) if "aprob" in c or "rechaz" in c]
    assert forma["estado"] in ("Completada", "Degradada")


# --- Caso de uso -----------------------------------------------------------------------


def test_sin_imagen_completa_en_modo_reglas_y_emite_el_evento():
    servicio, repo, almacen = sistema(ExtractorSimulado())
    p = servicio.prevalidar(DONANTE, LOTE, "borrador-1")
    assert (p.modo, p.estado, p.motivo_degradacion) == (Modo.REGLAS, Estado.COMPLETADA, None)
    assert repo.prevalidaciones[p.id] == p
    [entrada] = almacen.outbox
    assert entrada.evento.tipo == "PrevalidacionCompletada"
    assert entrada.evento.datos["modo"] == "Reglas"
    assert entrada.evento.datos["resultado"] == {
        "IncumpleRegla": 0,
        "Advertencia": 0,
        "Informativo": 0,
    }
    assert_nunca_aprueba_ni_rechaza(p)


def test_esc_cum_08_la_ia_detecta_fecha_distinta_y_el_dato_queda_por_confirmar():
    """@RF-CUM-04 @ESC-CUM-08: hallazgo de IA y dato extraído por confirmar (I-PRE-4)."""
    extraidos = DatosExtraidos("Pan tajado", date(2026, 12, 18), TipoFecha.DURACION_MINIMA)
    servicio, _, almacen = sistema(ExtractorSimulado(extraidos))
    p = servicio.prevalidar(DONANTE, LOTE, imagen=IMAGEN)
    assert (p.modo, p.estado) == (Modo.IA, Estado.COMPLETADA)
    assert [h.codigo for h in p.hallazgos] == ["IA-FECHA"]
    assert p.datos_extraidos.por_confirmar
    assert p.lote.fecha_limite == date(2026, 12, 20)  # lo declarado no se reemplaza
    assert p.traza.modelo == "simulado" and p.traza.latencia_ms is not None
    assert almacen.outbox[0].evento.tipo == "PrevalidacionCompletada"
    assert_nunca_aprueba_ni_rechaza(p)


@pytest.mark.parametrize(
    ("falla", "motivo"),
    [
        (IATiempoAgotado("20 s"), MotivoDegradacion.TIMEOUT),
        (IAErrorProveedor("500"), MotivoDegradacion.ERROR_PROVEEDOR),
        (IASalidaInvalida("no JSON"), MotivoDegradacion.SALIDA_INVALIDA),
        (IADeshabilitada("sin clave"), MotivoDegradacion.IA_DESHABILITADA),
    ],
)
def test_esc_cum_11_si_la_ia_falla_sigue_con_reglas_y_no_bloquea(falla, motivo):
    """@RF-CUM-05 @ESC-CUM-11: Degradada, modo Reglas, con motivo y los hallazgos de R-PRE."""
    vencido = LoteDeclarado(**{**LOTE.__dict__, "fecha_limite": date(2026, 12, 1)})
    servicio, _, almacen = sistema(ExtractorSimulado(falla=falla))
    p = servicio.prevalidar(DONANTE, vencido, imagen=IMAGEN)
    assert (p.modo, p.estado, p.motivo_degradacion) == (Modo.REGLAS, Estado.DEGRADADA, motivo)
    assert [h.codigo for h in p.hallazgos] == ["R-PRE-1"]  # las reglas corren igual
    assert p.datos_extraidos is None
    assert almacen.outbox[0].evento.tipo == "PrevalidacionDegradada"
    assert_nunca_aprueba_ni_rechaza(p)


def test_con_imagen_y_sin_extractor_queda_degradada_por_ia_deshabilitada():
    servicio, _, _ = sistema(None)
    p = servicio.prevalidar(DONANTE, LOTE, imagen=IMAGEN)
    assert (p.estado, p.motivo_degradacion) == (
        Estado.DEGRADADA,
        MotivoDegradacion.IA_DESHABILITADA,
    )


@pytest.mark.parametrize(
    "extractor",
    [
        ExtractorSimulado(DatosExtraidos("Pan", date(2026, 12, 18), TipoFecha.VENCIMIENTO)),
        ExtractorSimulado(falla=IAErrorProveedor("500")),
    ],
)
def test_los_logs_de_la_prevalidacion_no_llevan_la_imagen(extractor, caplog):
    """FR-012: ni los bytes de la imagen ni su forma en base64 aparecen en los logs."""
    contenido = b"ETIQUETA-SECRETA-0123456789"
    caplog.set_level("DEBUG")
    servicio, _, _ = sistema(extractor)
    servicio.prevalidar(DONANTE, LOTE, imagen=Imagen(contenido, "image/png"))
    assert caplog.records  # se registró algo: la prueba no pasa en vacío
    volcado = " ".join(str(r.__dict__) for r in caplog.records)
    for forma in (contenido.decode(), base64.b64encode(contenido).decode()):
        assert forma not in volcado


def test_solo_un_donante_prevalida():
    servicio, _, _ = sistema()
    with pytest.raises(NoAutorizado):
        servicio.prevalidar(Actor("u", "fundacion", Perfil.RECEPTORA), LOTE)


def test_consultar_solo_la_organizacion_que_la_pidio():
    servicio, _, _ = sistema()
    p = servicio.prevalidar(DONANTE, LOTE)
    assert servicio.consultar(DONANTE, p.id) == p
    with pytest.raises(NoEncontrado):
        servicio.consultar(Actor("u", "otra", Perfil.DONANTE), p.id)


def test_la_forma_serializada_ida_y_vuelta_conserva_la_prevalidacion():
    extraidos = DatosExtraidos("Pan", date(2026, 12, 18), TipoFecha.VENCIMIENTO)
    servicio, _, _ = sistema(ExtractorSimulado(extraidos))
    p = servicio.prevalidar(DONANTE, LOTE, "b-1", IMAGEN)
    assert prevalidacion_desde_dict(json.loads(json.dumps(prevalidacion_a_dict(p)))) == p


# --- Adaptador de Gemini con cliente simulado ------------------------------------------


class ClienteSimulado:
    def __init__(self, texto=None, falla=None, espera=None):
        self.texto, self.falla, self.espera = texto, falla, espera
        self.models = SimpleNamespace(generate_content=self._generar)
        self.peticiones = []

    def _generar(self, model, contents, config):
        self.peticiones.append((model, contents, config))
        if self.espera:
            self.espera.wait(5)
        if self.falla:
            raise self.falla
        return SimpleNamespace(text=self.texto)


def test_gemini_interpreta_una_respuesta_valida():
    cliente = ClienteSimulado(
        '{"producto": "Leche UHT", "fechaLimite": "2027-01-31", "tipoFecha": "vencimiento"}'
    )
    extractor = ExtractorEtiquetasGemini(None, "gemini-prueba", cliente=cliente)
    datos = extractor.extraer(b"img", "image/jpeg")
    assert datos == DatosExtraidos("Leche UHT", date(2027, 1, 31), TipoFecha.VENCIMIENTO)
    model, contents, config = cliente.peticiones[0]
    assert model == "gemini-prueba"
    assert config.response_mime_type == "application/json" and config.temperature == 0
    assert contents[0].inline_data.mime_type == "image/jpeg"


@pytest.mark.parametrize(
    "texto",
    [
        "no es json",
        '{"producto": "x"}',
        '{"producto": "x", "fechaLimite": "31/01/2027", "tipoFecha": null}',
        '{"producto": "x", "fechaLimite": null, "tipoFecha": "apto"}',
        '{"producto": "x", "fechaLimite": null, "tipoFecha": null, "aprobado": true}',
    ],
)
def test_gemini_salida_fuera_de_esquema(texto):
    with pytest.raises(IASalidaInvalida):
        interpretar_respuesta(texto)


def test_gemini_error_del_proveedor():
    extractor = ExtractorEtiquetasGemini(None, "m", cliente=ClienteSimulado(falla=OSError("red")))
    with pytest.raises(IAErrorProveedor):
        extractor.extraer(b"img", "image/png")


def test_gemini_tiempo_limite_impuesto_por_el_adaptador():
    soltar = threading.Event()
    extractor = ExtractorEtiquetasGemini(
        None, "m", cliente=ClienteSimulado("{}", espera=soltar), tiempo_limite_s=0.05
    )
    try:
        with pytest.raises(IATiempoAgotado):
            extractor.extraer(b"img", "image/png")
    finally:
        soltar.set()


def test_gemini_sin_clave_esta_deshabilitado():
    with pytest.raises(IADeshabilitada):
        ExtractorEtiquetasGemini(None, "m").extraer(b"img", "image/png")


def test_esc_cum_16_el_cortocircuito_envia_a_reglas_tras_fallos_consecutivos():
    """@NFR-CUM-01 @ESC-CUM-16: 5 fallos seguidos abren el circuito 60 s; luego se reintenta."""
    reloj = [0.0]
    interno = ExtractorSimulado(falla=IAErrorProveedor("caído"))
    circuito = ConCortocircuito(interno, umbral=5, pausa_s=60, reloj=lambda: reloj[0])
    for _ in range(5):
        with pytest.raises(IAErrorProveedor):
            circuito.extraer(b"img", "image/png")
    with pytest.raises(IATiempoAgotado):  # abierto: no llama a la IA
        circuito.extraer(b"img", "image/png")
    assert interno.llamadas == 5

    reloj[0] = 61.0  # pasó la pausa: deja pasar una llamada de prueba
    interno.falla, interno.resultado = None, DatosExtraidos("Pan", None, None)
    assert circuito.extraer(b"img", "image/png").producto == "Pan"
    assert interno.llamadas == 6
