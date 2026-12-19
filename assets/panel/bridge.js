/* Puente JS → Python local. Reemplaza la CLI simulada del artefacto 1. */
(function () {
  const base = ''; // mismo origen: http://127.0.0.1:PORT

  async function post(path, body) {
    const r = await fetch(base + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body || {})
    });
    const text = await r.text();
    let data; try { data = JSON.parse(text); } catch { data = { raw: text }; }
    if (!r.ok) throw new Error(data.detail || text);
    return data;
  }

  const DZR = {
    // Equivalente a: dzr❯ <command> [args...] --flags
    async cli(command, args = [], flags = {}) {
      return post('/api/cli', { command, args, flags });
    },
    async registry() {
      const r = await fetch('/api/registry');
      return r.json();
    },
    async saveRegistry(payload) {
      const r = await fetch('/api/registry', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      return r.json();
    },
    async bridgeCsv() { return post('/api/bridge/csv'); },
    async sprite(palette = 'dzrl') { return post('/api/sprite', { palette }); },
    async oracle() { return post('/api/oracle'); },
    async health() { const r = await fetch('/api/health'); return r.json(); }
  };
  window.DZR = DZR;

  // Aviso a la app nativa
  window.addEventListener('load', () => {
    console.log('[dzr] bridge ready · port=' + location.port);
  });
})();