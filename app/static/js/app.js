/**
 * PayAdapter Frontend
 * Gestiona llamadas AJAX a la API Flask y actualiza la UI.
 */

const API = {
  ORDENES:           '/api/ordenes',
  PROVEEDORES:       '/api/proveedores',
  CAMBIAR_PROVEEDOR: '/api/proveedores/cambiar',
};

// ── Helpers ──────────────────────────────────────────────────────────────────

async function fetchJSON(url, options = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  const data = await res.json();
  return { ok: res.ok, status: res.status, data };
}

function show(el, cls, html) {
  el.className = `${el.dataset.baseClass || 'result-box'} ${cls}`;
  el.innerHTML = html;
  el.classList.remove('oculto');
}

function hide(el) {
  el.classList.add('oculto');
  el.innerHTML = '';
}

// ── Proveedores ───────────────────────────────────────────────────────────────

async function cargarProveedores() {
  const grid = document.getElementById('proveedor-grid');
  const msg  = document.getElementById('proveedor-mensaje');

  const { ok, data } = await fetchJSON(API.PROVEEDORES);
  if (!ok) { show(msg, 'toast error', 'Error al cargar proveedores.'); return; }

  // Topbar pill
  const pill = document.getElementById('pill-text');
  const dot  = document.querySelector('.pill-dot');
  if (pill) pill.textContent = `Proveedor ${data.activo?.toUpperCase()} activo`;
  if (dot)  dot.style.background = data.activo === 'v1' ? '#6366f1' : '#10b981';

  // Stat proveedor
  const statProv = document.getElementById('stat-proveedor');
  if (statProv) statProv.textContent = data.activo?.toUpperCase();

  grid.innerHTML = data.proveedores.map(p => `
    <div class="proveedor-card ${p.activo ? 'activo' : ''}"
         data-id="${p.id}"
         onclick="seleccionarProveedor('${p.id}')">
      ${p.activo ? '<span class="badge-activo">Activo</span>' : ''}
      <h3>${p.nombre}</h3>
      <p class="api-sig" title="${p.descripcion}">${p.descripcion}</p>
    </div>
  `).join('');

  hide(msg);
}

async function seleccionarProveedor(id) {
  const msg = document.getElementById('proveedor-mensaje');
  msg.dataset.baseClass = 'toast';

  const { ok, data } = await fetchJSON(API.CAMBIAR_PROVEEDOR, {
    method: 'POST',
    body: JSON.stringify({ proveedor: id }),
  });

  if (!ok) {
    show(msg, 'toast error', data.error || 'Error al cambiar proveedor.');
    return;
  }

  show(msg, 'toast exito',
    `Cambiado a <strong>${data.nombre}</strong>. Próximas órdenes usarán este proveedor.`
  );

  await Promise.all([cargarProveedores(), cargarOrdenes()]);
}

// ── Crear Orden ───────────────────────────────────────────────────────────────

document.getElementById('orden-form').addEventListener('submit', async (e) => {
  e.preventDefault();

  const resultado  = document.getElementById('orden-resultado');
  resultado.dataset.baseClass = 'result-box';
  const btn        = document.getElementById('btn-submit');

  const clienteId = document.getElementById('clienteId').value.trim();
  const monto     = parseFloat(document.getElementById('monto').value);
  const itemsRaw  = document.getElementById('items').value.trim();

  if (!clienteId || !monto || !itemsRaw) {
    show(resultado, 'result-box error', '&#9888; Todos los campos son obligatorios.');
    return;
  }

  const items = itemsRaw.split(',').map(s => s.trim()).filter(Boolean);

  btn.classList.add('loading');
  btn.innerHTML = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24" style="animation:spin .7s linear infinite"><polyline points="20 6 9 17 4 12"/></svg> Procesando...';
  show(resultado, 'result-box', '<em style="color:var(--muted)">Procesando pago...</em>');

  const { ok, data } = await fetchJSON(API.ORDENES, {
    method: 'POST',
    body: JSON.stringify({ clienteId, monto, items }),
  });

  btn.classList.remove('loading');
  btn.innerHTML = '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5" viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg> Procesar Pago';

  if (!ok) {
    show(resultado, 'result-box error', `&#9888; ${data.error || 'Error en la solicitud'}`);
    return;
  }

  const estado = data.orden?.estado || 'error';
  const auth   = data.orden?.codigo_autorizacion || '—';

  show(resultado, 'result-box exito', `
    <div style="display:flex;align-items:center;gap:.5rem;margin-bottom:.5rem">
      <strong>Orden creada</strong>
      <span class="badge badge-${estado}">${estado.toUpperCase()}</span>
    </div>
    <div style="display:flex;flex-direction:column;gap:.25rem;font-size:.8rem">
      <span>ID: <span class="mono">${data.orden?.id}</span></span>
      <span>Auth: <span class="mono">${auth}</span></span>
      <span>Proveedor: <strong>${data.proveedor_usado?.toUpperCase()}</strong></span>
    </div>
    <details style="margin-top:.6rem">
      <summary style="font-size:.75rem;cursor:pointer;color:var(--muted)">Ver JSON</summary>
      <pre>${JSON.stringify(data, null, 2)}</pre>
    </details>
  `);

  e.target.reset();
  await cargarOrdenes();
});

// ── Historial ─────────────────────────────────────────────────────────────────

function formatFecha(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  return d.toLocaleString('es-CO', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}

async function eliminarOrden(id) {
  if (!confirm(`¿Eliminar la orden #${id}? Esta acción no se puede deshacer.`)) return;
  const { ok, data } = await fetchJSON(`${API.ORDENES}/${id}`, { method: 'DELETE' });
  if (!ok) {
    alert(data.error || 'Error al eliminar la orden.');
    return;
  }
  await cargarOrdenes();
}

async function cargarOrdenes() {
  const container = document.getElementById('ordenes-container');
  const btn       = document.getElementById('btn-refrescar');

  btn.classList.add('spinning');

  const { ok, data } = await fetchJSON(API.ORDENES);
  btn.classList.remove('spinning');

  if (!ok) {
    container.innerHTML = '<div class="empty-state"><p>Error al cargar órdenes.</p></div>';
    return;
  }

  const ordenes = data.ordenes || [];

  // Actualizar stats
  const aprobadas  = ordenes.filter(o => o.estado === 'confirmada' || o.estado === 'aprobado').length;
  const rechazadas = ordenes.filter(o => o.estado === 'rechazado' || o.estado === 'fallida' || o.estado === 'cancelada').length;
  document.getElementById('stat-total').textContent      = ordenes.length;
  document.getElementById('stat-aprobadas').textContent  = aprobadas;
  document.getElementById('stat-rechazadas').textContent = rechazadas;

  if (ordenes.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <svg width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24" opacity=".3">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
          <polyline points="14 2 14 8 20 8"/>
        </svg>
        <p>No hay órdenes registradas aún.</p>
      </div>`;
    return;
  }

  container.innerHTML = `
    <table class="ordenes-table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Cliente</th>
          <th>Monto</th>
          <th>Estado</th>
          <th>Proveedor</th>
          <th>Fecha</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        ${ordenes.map(o => `
          <tr>
            <td><span class="mono">${o.id}</span></td>
            <td>${o.cliente_id}</td>
            <td><strong>$${Number(o.monto).toFixed(2)}</strong></td>
            <td><span class="badge badge-${o.estado || 'error'}">${(o.estado || '—').toUpperCase()}</span></td>
            <td><span class="mono prov-tag">${(o.proveedor || '—').toUpperCase()}</span></td>
            <td style="color:var(--muted);white-space:nowrap">${formatFecha(o.fecha)}</td>
            <td>
              <button class="btn-del" title="Eliminar orden #${o.id}"
                      onclick="eliminarOrden(${o.id})">
                <svg width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24">
                  <polyline points="3 6 5 6 21 6"/>
                  <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>
                  <path d="M10 11v6M14 11v6"/>
                  <path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>
                </svg>
              </button>
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
    <p class="table-footer">
      ${data.total} orden(es) &nbsp;·&nbsp; Proveedor activo: <strong>${data.proveedor_activo?.toUpperCase()}</strong>
    </p>
  `;
}

document.getElementById('btn-refrescar').addEventListener('click', cargarOrdenes);

// ── Init ──────────────────────────────────────────────────────────────────────

(async () => {
  await cargarProveedores();
  await cargarOrdenes();
})();
