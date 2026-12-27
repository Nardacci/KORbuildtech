/* KORbuild — o formulário de projeto que a pessoa está digitando não some quando a conta é relida (voltar de outra janela, renovação do token).
 * Conta real, banco local: python3 -m http.server 8123 &  →  bash tools/supabase-local.sh  →  node tests/formulario-protegido.test.mjs */
import { chromium } from 'playwright';
import { BASE, esperarAte, irPara, abrirComo, garantirEmpresaFluxo, apagarEmpresaFluxo } from './_fluxo-dados.mjs';

let falhas = 0;
const verificar = (c, t, d) => { if (c) console.log('  ok  ' + t); else { falhas++; console.log('FALHA ' + t + (d !== undefined ? ' · ' + JSON.stringify(d).slice(0, 300) : '')); } };
if (!(await fetch(BASE).then((r) => r.ok, () => false))) { console.error('O servidor não responde em ' + BASE); process.exit(2); }
await apagarEmpresaFluxo();
await garantirEmpresaFluxo({ catalogo: false });
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined });
const a = await abrirComo(browser, 'admin');
const { p } = a;
await a.ctx.route('https://nominatim.openstreetmap.org/search**', (r) => r.fulfill({ json: [] }));
try {
  await irPara(p, '#/measure/projeto/novo', '#form-projeto');
  const valores = () => p.evaluate(() => Object.fromEntries(['nome', 'endereco', 'cidade', 'estado', 'zip'].map((n) => [n, (document.querySelector('#form-projeto [name="' + n + '"]') || {}).value])));
  await p.fill('[name="nome"]', 'Casa Thompson'); await p.fill('[name="endereco"]', '88 Bridge St'); await p.fill('[name="cidade"]', 'Manchester'); await p.fill('[name="estado"]', 'NH'); await p.fill('[name="zip"]', '03104');
  const antes = await valores();
  // a pessoa volta de outra janela: o Supabase reemite SIGNED_IN e o app relê a conta
  const emitido = await p.evaluate(async () => { const c = await import('/js/conta.js'); const sb = c.cliente(); if (!sb || !sb.auth._notifyAllSubscribers) return false; await sb.auth._notifyAllSubscribers('SIGNED_IN', c.conta.sessao); return true; });
  verificar(emitido, 'o evento de login foi reemitido (é o que o Supabase faz quando a pessoa volta para a janela)');
  await p.waitForTimeout(1500);
  const depois = await valores();
  verificar(JSON.stringify(antes) === JSON.stringify(depois) && depois.zip === '03104', 'endereço, cidade, estado e ZIP continuam no formulário depois que a conta é relida', depois);
  verificar(await p.locator('#form-projeto').count() === 1, 'o formulário não foi redesenhado');
} finally { await browser.close(); await apagarEmpresaFluxo(); }
console.log(falhas ? falhas + ' falha(s)' : 'Todas as verificações passaram.');
process.exit(falhas ? 1 : 0);
