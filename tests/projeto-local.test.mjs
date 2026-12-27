/* KORbuild — o local da obra no formulário do projeto: o endereço traz latitude e longitude, e digitar as coordenadas não tira o mapa do lugar.
 * Uso: python3 -m http.server 8123 & node tests/projeto-local.test.mjs [http://localhost:8123/]   (protótipo ?demo; o Nominatim é simulado) */
import { chromium } from 'playwright';
const BASE = (process.argv[2] || 'http://localhost:8123/') + '?demo';
let falhas = 0;
const verificar = (c, t) => { if (c) console.log('  ok  ' + t); else { falhas++; console.log('FALHA ' + t); } };
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined });
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
await ctx.addInitScript(() => { try { localStorage.setItem('kbt.idioma', 'pt'); localStorage.setItem('kbt.versao', 'primeira'); } catch { /* sem armazenamento */ } });
const erros = [];
const p = await ctx.newPage();
p.on('pageerror', (e) => erros.push(e.message));
const buscas = [];
await ctx.route('https://api.open-meteo.com/**', (r) => r.abort());
await ctx.route('https://fonts.**', (r) => r.abort());
await ctx.route('https://tile.openstreetmap.org/**', (r) => r.abort());
await ctx.route('https://nominatim.openstreetmap.org/search**', (r) => {
  const q = decodeURIComponent(new URL(r.request().url()).searchParams.get('q'));
  buscas.push(q);
  if (/88 Bridge St/i.test(q)) return r.fulfill({ json: [{ lat: '42.9876543', lon: '-71.4654321' }] });
  if (/Concord/i.test(q) && !/Rua Inexistente/i.test(q)) return r.fulfill({ json: [{ lat: '43.2081', lon: '-71.5376' }] });
  return r.fulfill({ json: [] });
});
await p.goto(BASE); await p.waitForSelector('#form-login', { timeout: 30000 });
await p.evaluate(() => localStorage.setItem('kbt.sessao', 'u-tom'));
await p.goto('about:blank'); await p.goto(BASE + '#/measure/projeto/novo'); await p.waitForSelector('#form-projeto', { timeout: 15000 });
await p.waitForFunction(() => document.querySelector('#mapa-obra .leaflet-container, #mapa-obra .leaflet-pane'), null, { timeout: 15000 }).catch(() => {});
const visivel = () => p.evaluate(() => { const el = document.getElementById('mapa-obra'), pino = el.querySelector('.leaflet-marker-icon'); if (!pino) return false; const a = el.getBoundingClientRect(), b = pino.getBoundingClientRect(); return b.left >= a.left && b.right <= a.right && b.top >= a.top && b.bottom <= a.bottom; });

// 1) o endereço completo traz as coordenadas (busca automática ao sair do campo)
await p.fill('[name="endereco"]', '88 Bridge St'); await p.fill('[name="cidade"]', 'Manchester'); await p.fill('[name="estado"]', 'NH');
await p.locator('[name="estado"]').blur();
await p.waitForFunction(() => document.getElementById('ob-lat').value !== '', null, { timeout: 8000 }).catch(() => {});
verificar(await p.inputValue('#ob-lat') === '42.987654' && await p.inputValue('#ob-lon') === '-71.465432', 'o endereço preenche latitude e longitude (primeiro ponto)');
verificar(await visivel(), 'o pino aparece no mapa, dentro da área visível');
// 2) a busca automática não troca o que a pessoa já marcou
await p.fill('[name="cidade"]', 'Concord'); await p.locator('[name="cidade"]').blur(); await p.waitForTimeout(1200);
verificar(await p.inputValue('#ob-lat') === '42.987654', 'mudar a cidade não troca a coordenada já marcada');
// 3) o botão "Achar pelo endereço" troca de propósito
await p.fill('#ob-lat', ''); await p.fill('#ob-lon', '');
await p.click('[data-acao="obra-buscar-endereco"]');
await p.waitForFunction(() => document.getElementById('ob-lat').value !== '', null, { timeout: 8000 }).catch(() => {});
verificar(await p.inputValue('#ob-lat') === '42.987654' || await p.inputValue('#ob-lat') === '43.2081', 'o botão busca de novo pelo endereço');
// 4) digitar a coordenada à mão: com UMA só preenchida o mapa não pula; com as duas, o pino vai para lá
await p.fill('#ob-lat', ''); await p.fill('#ob-lon', '');
await p.fill('#ob-lat', '42.9'); await p.waitForTimeout(300);
verificar(await visivel(), 'só com a latitude digitada o pino não sai da área visível (antes pulava para a longitude 0)');
await p.fill('#ob-lon', '-71.4'); await p.waitForTimeout(300);
verificar(await visivel(), 'com latitude e longitude digitadas o pino fica no mapa');
await p.fill('#ob-lat', ''); await p.waitForTimeout(200);
verificar(await visivel(), 'apagar o campo não tira o pino do lugar');
// 5) endereço que não existe: avisa e não preenche
await p.fill('#ob-lat', ''); await p.fill('#ob-lon', '');
await p.fill('[name="endereco"]', 'Rua Inexistente 999'); await p.fill('[name="cidade"]', 'Cidadeninguem'); await p.fill('[name="estado"]', 'ZZ');
await p.click('[data-acao="obra-buscar-endereco"]'); await p.waitForTimeout(1200);
verificar(await p.inputValue('#ob-lat') === '' && /Não achei esse endereço/.test(await p.locator('body').innerText()), 'endereço inexistente: avisa e deixa os campos vazios');
// 6) na aba Plantas o nome da folha abre o desenho (antes era só texto: só a aba Takeoff abria)
await p.goto('about:blank'); await p.goto(BASE + '#/measure/projeto/pj-casa/plans'); await p.waitForSelector('.tabela-plantas', { timeout: 15000 });
const linkFolha = p.locator('.tabela-plantas tbody tr td:first-child a[href^="#/measure/folha/"]').first();
verificar(await linkFolha.count() === 1, 'na aba Plantas o nome da folha é um link para o desenho');
await linkFolha.click(); await p.waitForTimeout(800);
verificar(/#\/measure\/folha\//.test(p.url()), 'o link abre a folha para medir', p.url());
verificar(erros.length === 0, 'nenhum erro de JavaScript' + (erros.length ? ': ' + erros[0] : ''));
await browser.close();
console.log(falhas ? falhas + ' falha(s)' : 'Todas as verificações passaram.');
process.exit(falhas ? 1 : 0);
