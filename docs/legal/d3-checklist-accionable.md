# D3 accionable — evidencia concreta que falta juntar

> Complementa `docs/legal/ip-gate-checklist.md` (tabla D3.1–D3.6). Aquí está el **qué juntar**, en **qué orden**, y qué significa "cerrado".
> Regla dura: sin D3.1–D3.6 completo y con evidencia enlazada, **no se carga KB real** ni se reutiliza know-how de clientes.

## Orden recomendado (por dependencia)

1. **D3.2 (NDA)** — es lo primero porque habilita compartir material y datos para las demás evidencias.
2. **D3.1 (Contrato/SOW)** — define titularidad y entregables; sin esto no se sabe qué es reutilizable.
3. **D3.3 (Derecho de uso del contenido)** — confirmación escrita del cliente sobre su propia KB.
4. **D3.4 (Tratamiento de datos)** — roles, retención, borrado, subencargados.
5. **D3.5 (Lista "no reutilizar")** — para que nada de clientes anteriores entre sin permiso.
6. **D3.6 (Aprobación de carga)** — el cierre final explícito antes de tocar KB real.

## Qué juntar por ítem

### D3.1 — Contrato / SOW revisado
- Cláusula de **titularidad** de código, entregables y know-how (señalar artículo y página).
- Definición de **entregable del piloto** (qué recibe el cliente: servicio, no código).
- Confirmación de que el know-how del cliente **no pasa a ser propiedad** del proveedor salvo acuerdo.
- **Cierre**: contrato/SOW firmado + cláusulas relevantes enlazadas.

### D3.2 — NDA / confidencialidad
- NDA vigente **firmado por ambas partes**.
- Alcance claro: qué se considera confidencial, duración, y tratamiento del material aportado.
- **Cierre**: NDA firmado + alcance documentado.

### D3.3 — Derecho de uso del contenido aportado
- Email/documento del cliente confirmando que **la KB que aporta es suya** o que **tiene derecho a usarla**.
- Si hay contenido de terceros (imágenes, textos), confirmación de licencia/permiso.
- **Cierre**: confirmación escrita con remitente/rol identificable.

### D3.4 — Tratamiento de datos
- Roles (responsable/encargado), **finalidad**, **retención** y **borrado**.
- Subencargados si los hay (hosting, LLM, canal).
- Base legal (legítimo interés/consentimiento/ejecución de contrato).
- **Cierre**: DPA/acuerdo firmado o cláusula equivalente.

### D3.5 — Lista "no reutilizar"
- Inventario explícito de **qué NO entra**: nombres, marcas, datos, prompts, reglas, ejemplos de clientes anteriores.
- Confirmación de que el perfil demo (Aurora) es **100 % sintético** y no contiene ese material.
- **Cierre**: lista firmada/revisada + barrido anti-fuga (`git grep` / mapa interno) en verde.

### D3.6 — Aprobación de carga de KB real
- Aprobación **explícita por escrito** (email/documento) con fecha y responsable.
- Declaración de que se han cumplido D3.1–D3.5.
- **Cierre**: email/documento de aprobación enlazado en el registro del piloto.

## Definición de "cerrado"

- Cada ítem tiene **evidencia enlazada** (no un check vacío).
- El **responsable legal/comercial** marca el cierre con nombre y fecha.
- Si hay **duda** sobre titularidad o derecho de uso → **bloqueo automático** y se escala.

## Registro por piloto (plantilla)

```text
Piloto:        [P01/P02/P03]
Sponsor:       [NOMBRE / ROL]
Canal:         [PLACEHOLDER]
Fecha revisión: [FECHA]
Resultado gate: [ABIERTO / BLOQUEADO / CERRADO]
KB real cargada: [SÍ/NO — solo SÍ si D3.1-D3.6 cerrado]
Aprobado por:  [NOMBRE, ROL, FECHA]
```

## Nota

Esto no sustituye asesoramiento legal. Antes de firmar o cargar material real, revisar con asesoría.
