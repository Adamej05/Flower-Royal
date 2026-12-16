# Květinová bitva (pracovní název)

Tahová dělostřelecká hra pro 2 hráče v prohlížeči (styl Worms, ale s květinami). Hobby projekt.
Celá hra je zatím jeden soubor `index.html` (HTML + CSS + JS, bez knihoven a bez buildu).

## Stav (krok 1 hotový, 2026-12-16)
- Lokální hra na jednom PC (hot-seat), 2 hráči, 2 až 4 květiny na hráče.
- Náhodný zničitelný terén, plovoucí ostrůvky, jeskyně, voda dole (pád = smrt).
- Tahy 30 s, po výstřelu 3 s na ústup, vítr se mění každý tah, poškození pádem.
- Zbraně: Trn, Semínková bomba (odrazy, rozprskne 5 semínek), Kyselý déšť (mrak s kapkami).
- Grafika je kreslená kódem (canvas), žádné obrázky.

## Online (krok 2 hotový, 2026-12-16)
- Sekce `// ====== ONLINE ======`. PeerJS 1.5.5 z unpkg, načítá se až po kliknutí na Online (lokální hra funguje i offline). Signalizace: veřejný server PeerJS (0.peerjs.com), pak přímé WebRTC.
- Hostitel = tým 0, dostane odkaz `...#kod` (peer id `kvbitva-kod`). Připojený = tým 1, po připojení pošle `hello`, hostitel pošle `start` (semínko, jména, počet květin, číslo hry `g`).
- Lockstep: vstupy vyrábí jen hráč, jehož tým je na tahu (`netStep()`), posílá dávky `{t:'in',g,a:[[tick,bity,zbraň]...],h:[tick,hash]}`. Druhý je přehrává, při zpoždění dohání. Každých 120 ticků kontrolní součet `stateHash()`, při rozdílu nápis desync.
- Ping každé 2 s, 20 s ticha = „Soupeř se odpojil“. „Hrát znovu“ online: host začne hned, připojený pošle `again`.
- Claude Artifacts blokují WebRTC, online musí běžet na GitHub Pages (nebo jiném hostingu).
- Test: `test/test.mjs` + `test/fakepeer.js` (náhrada PeerJS přes BroadcastChannel, 2 stránky v Playwright). Spuštění: `node test.mjs cesta/index.html`, Chromium v /opt/pw-browsers.

## Vzhled (redesign 2026-12-16, „akční moderní“)
- Tmavé neonové UI: fonty Bungee (nadpisy, čísla) + Rubik (texty) z Google Fonts. Týmové barvy v `TEAMS` (`petal`, `dark`, `rgb` pro průhlednost).
- Pozadí: soumračná obloha `bcv` + 3 vrstvy kopců `LAY` pro paralaxu (`paintBg()`). Vzhled používá vlastní náhodu `cR` (semínko `COS`), herní `R()` se nemění.
- Terén `paintTerrain()`: tráva s okrajem, vrstvy hlíny, kamínky, stínované okraje, ozdoby (tráva, kytičky, houby, kameny). `carve()` kreslí ohořelý okraj kráteru (kyselina zeleně).
- Kamera `camera()`: na začátku tahu zoom na hráče, při letu sleduje střelu, jinak celá mapa. Jen vykreslování, logiku neovlivní. Šipka u horního okraje = střela mimo obraz.
- Efekty `ev(typ,...)`: volá se z logiky (výbuch, zásah, K.O., šplouchnutí, výstřel, odraz, doskok, tah, konec hry), dělá jen částice, nápisy a zvuk (`Math.random`). Částice `parts` mají typ `t`: fire, smoke, spark, glow, ring, deb, petal, conf, drop.
- Zvuk: syntetizovaný přes Web Audio (`sfx`, `chargeSnd`), žádné soubory. Tlačítko Zvuk v hlavičce, ukládá se do localStorage `kvetiny-snd`.
- HUD `drawHud()`: týmové panely, kruhový časovač, vítr s animovanými šipkami, banner „Na tahu“, online stav. Lišta zbraní je HTML (`#weapons`), barva aktivního týmu přes CSS proměnnou `--team`.

## Ovládání
← → chůze, ↑ ↓ míření, Mezerník podržet = síla, Enter skok, 1/2/3 nebo Tab = zbraň.

## Architektura (sekce v `<script>`, označené `// ====== NÁZEV ======`)
- **KONSTANTY**: logická plocha 1600×900, `WATER`, gravitace `G`, `WIND_K`, délka tahu `TURN`, ústup `RETREAT`. Simulace běží v pevném kroku 60 Hz (`STEP`).
- **ZBRANĚ**: `WEAPONS` (co hráč vybírá: id, název, popis, rychlost) a `KIND` (chování střely: vliv větru, poloměr výbuchu `rad`, poškození `dmg`, odhoz `push`, `bounce`, `fuse` v tickách, `cluster`, `cloud`). Novou zbraň přidáš záznamem do obou + případně větví v `detonate()` a `drawProj()`.
- **TERÉN**: `mask` = `Uint8Array(W*H)`, 1 = zem. `solid(x,y)` je jediný dotaz na kolize. `genTerrain()` generuje mapu, `paintTerrain()` ji jednou vykreslí do `tcv`, `carve()` vyřízne kráter v masce i v obrázku.
- **NÁHODA**: `mkRng(seed)`; herní logika používá jen `R()`. `Math.random()` jen pro kosmetiku (částice, třesení).
- **STAV HRY**: `flowers`, `proj` (střely), `clouds` (kyselé mraky), `parts`/`pops` (jen efekty), `S` = stav tahu (`state`: menu | aim | flight | retreat | settle | over, `team`, `cur`, `timer`, `wind`, `wpn[team]`, `power`...).
- **JEDEN HERNÍ KROK**: `tick(inp)` posune simulaci o 1/60 s. `inp = {l,r,u,d,fire,jump,wpn}`. Fyzika květin `phys()`, `walk()`, `jump()`, `land()`; střely `stepProj()`, `detonate()`, `explode()`, `hurt()`, `kill()`.
- **VSTUP**: klávesnice -> `readInput()` vytvoří `inp` pro daný tick.
- **KRESLENÍ**: `draw()` (pozadí `bcv`, terén `tcv`, květiny, střely, voda, HUD). Odděleno od logiky.
- **SMYČKA**: `requestAnimationFrame` + akumulátor, `tick()` jen mimo menu, `fx()` vždy.
- `window.__game` zpřístupňuje stav a `tick` pro testy.

## Poznámky pro další kroky
- **Dočasná grafika (2026-12-16)**: sekce `// ====== SPRITY ======`. SVG z `grafika/placeholder/` vložené do `SPR_SRC` (bez metadat), předkreslené do canvasu. Druhy: tým 0 růže + masožravka, tým 1 slunečnice + kaktus (`SPECIES`, kosmetické pole `f.sp`, není v `stateHash`). `drawFlowerSpr()`, `drawProj()` a ikony zbraní je používají; dokud se nenačtou, kreslí se původní kód. Výměna za PNG: do `SPR_SRC[klíč]` dej URL/data URL, velikost v `SPR_SIZE`.
- **Grafika (krok 3)**: kreslení květin je v `drawFlower()`, střel v `drawProj()`, pozadí v `paintBg()`, textura země v `paintTerrain()`. Sprity nahradí tyto funkce; hitbox květiny: nohy v (x,y), střed hlavy ~ (x, y-20), výška ~ 40 px.
- Test: `/home/claude/t/test.mjs` (Playwright, lokální, nemusí přežít) spouští hru, střílí a simuluje celou hru přes `__game.tick`.
