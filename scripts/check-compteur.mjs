#!/usr/bin/env node
// Vérifie l'instrumentation du compteur (eu) — liste figée au 2026-12-03.
import fs from 'node:fs';
const files = ["index.html", "blog/cabo-eletrico-tipos.html", "blog/instalar-campainha.html", "blog/lampada-pisca.html", "blog/interruptor-nao-funciona.html", "blog/instalar-tomada-extra.html", "blog/disjuntor-dispara-noite-causas-solucoes.html", "blog/quadro-eletrico-antigo-modernizar.html", "blog/fusivel-queima-causas.html", "blog/curto-circuito-causas.html", "blog/instalar-tomada-exterior.html", "blog/cabo-eletrico-danificado-arranjar.html", "blog/curto-circuito.html", "blog/eletricista-urgente-braganca-24h-premium.html", "blog/extensao-eletrica-segura.html", "blog/instalar-detetor-fumo.html", "blog/ligar-placa-inducao.html", "blog/tomada-nao-funciona.html", "certiel-dgeg.html", "eletricista-carrazedo-de-montenegro.html"];
const TAG = '<script src="/counter.js" defer></script>';
let ok = 0, bad = [];
for (const f of files) {
  const h = fs.readFileSync(new URL('../' + f, import.meta.url), 'utf8');
  const n = h.split(TAG).length - 1;
  if (n === 1) ok++; else bad.push(f + ' (' + n + ')');
}
const vj = JSON.parse(fs.readFileSync(new URL('../vercel.json', import.meta.url), 'utf8'));
const rw = vj.rewrites || [];
const hasTel = rw.some(r => r.source === '/r/telefone' && r.destination === '/api/r?kind=tel');
const hasWa = rw.some(r => r.source === '/r/whatsapp' && r.destination === '/api/r?kind=wa');
console.log('pages=' + files.length + ' injectées=' + ok + ' doublons=' + (files.length - ok) + ' rewrites=' + (hasTel && hasWa ? 'OK' : 'KO'));
if (bad.length || !hasTel || !hasWa) { console.error('KO', bad, hasTel, hasWa); process.exit(1); }
