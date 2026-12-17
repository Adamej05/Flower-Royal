# Flower Royal (dříve pracovně Květinová bitva)

Tahová dělostřelecká hra pro 2 hráče v prohlížeči (styl Worms, ale s květinami). Hobby projekt.
Celá hra je zatím jeden soubor `index.html` (HTML + CSS + JS, bez knihoven a bez buildu).

## Stav (krok 1 hotový, 2026-12-16)
- Lokální hra na jednom PC (hot-seat), 2 hráči, 2 až 4 květiny na hráče.
- Náhodný zničitelný terén, plovoucí ostrůvky, jeskyně, voda dole (pád = smrt).
- Tahy 30 s, po výstřelu 3 s na ústup, vítr se mění každý tah, poškození pádem.
- Zbraně: Trn, Semínková bomba (odrazy, rozprskne 5 semínek), Kyselý déšť (mrak s kapkami). Další viz „Mapy, zbraně a odemykání“.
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

## Postavy a styl podle Pepovy grafiky (2026-12-16)
- Vzor: `grafika/postavy/ui_navrh_flower_royal.jpg` (v projektových souborech). Lesní den, tmavé panely, tým 0 zelený (`#8bea3c`), tým 1 růžový (`#ff4fa3`), logo FLOWER / ROYAL.
- Postavy: atlasy `assets/postavy/{ruze,slunecnice,kaktus}.webp` + portréty `*_portret.webp`. Snímky popisuje `CHAR_META` v index.html (akce klid, chuze, mireni, zasah, smrt, skok; [x,y,š,v,kotvaX,kotvaY], 2x rozlišení, kotva = nohy). Výška ve hře `CHAR_H`.
- Atlasy vyrábí `nastroje/build_atlas.py <složka se sprite sheety> assets/postavy` (Python + Pillow). Sprite sheety pojmenované `postava_akce_Nsnimku.png`. Kaktus je jeden velký list (`kaktus_sprite_sheet_C_pouzity.png`), řádky a sloupce hledá `nastroje/seg.py`.
- Animace jen ve vykreslování (`animOf()`), logiku ani online synchronizaci neovlivní. Mrtvá postava zůstane ležet (poslední snímek smrti).
- Týmy: `SPECIES` = tým 0 růže + kaktus, tým 1 slunečnice (masožravka zatím chybí). Když se obrázky nenačtou (např. jen samotné index.html), kreslí se staré SVG.
- Ikony zbraní `assets/ikony/` jsou vyříznuté z návrhu UI. HUD: týmové panely s portréty, čas uprostřed, větroměr, minimapa, karta postavy se sílou výstřelu.

## Mapy, zbraně a odemykání (2026-12-16)
- Mapy `MAPS` + větve v `genTerrain(map)`: Zelené kopce, Souostroví, Kaňon, Dvě věže, Jeskyně. V menu (i online u hostitele) výběr mapy nebo Náhodná. Online posílá hostitel id mapy ve zprávě `start` (`map`).
- `TOP` (43 % výšky) = nad touto čarou nikdy není zem, aby ostrůvky a postavy nebyly schované pod HUD. Plovoucí ostrůvky dělá `islands()`, hledá místo s volným prostorem pod sebou.
- Květin na hráče 1 až 4.
- Poškození všech zbraní +20 % (hodnoty `dmg` v `KIND`). `g` v `KIND` = násobek gravitace střely (trn 0,45, ostatní 0,7 až 0,75, semínka a kapky 1). Kyselý mrak vzniká vždy ve výšce `TOP-55`, nad terénem.
- Nové zbraně: **Kořenový úder** (`root` -> po dopadu `rootrun`, který se 6× prorve zemí dopředu a vybuchne) a **Včelí roj** (`bee`, 3 včely, po 24 tickách se navádějí na nejbližšího soupeře, vlastní tým netrefí přímo).
- Odemykání v zápase: `WEAPONS[i].un` = podmínky, stačí jedna: `turn` (n-tý vlastní tah), `dmg` (poškození způsobené soupeři, `S.dealt`), `lost` (podíl ztracených životů týmu). Kontrola `checkUnlock()` na začátku tahu, stav `S.ok[tým][zbraň]`. Zamčenou zbraň `tick()` nepovolí. Nápis „Nová zbraň“ pod větroměrem (`V.unl`).
- Aktuálně: Trn hned, Semínková bomba 2. tah, Kořenový úder po 50 poškození, Kyselý déšť 4. tah, Včelí roj po ztrátě 40 % životů nebo 7. tah.

## Vyvážení a pohyb (2026-12-16 večer)
- Zásah: střela trefí postavu v kapsli od nohou po hlavu (`hitF`), výbuch měří vzdálenost k nejbližšímu bodu této kapsle (dřív ke středu trupu, výbuch u hlavy postavy v jámě nedal nic).
- Krátery `carve()`: nepravidelný okraj podle `craterR()` (jen `hsh()`, deterministické), jemně tmavší hlína, žádné světlé kroužky.
- Zásada poškození: nejvíc zbraně na odhad (Semínková bomba 48, semínka 19, kapky 7), naváděné včely jen 10 za kus, kořen 13 za výbuch.
- Pohyb za tah `MOVE` = 170 px chůze (ústup ze stejné zásoby), skok stojí `JUMP_COST` = 28. Ukazatel POHYB v kartě postavy vlevo dole.

## Bonusy, Obří dýně, 1. kolo, odveta (2026-12-16 večer)
- Pohyb `MOVE` 110 px (v 1. kole dvojnásobek). Trn 41, Kyselý déšť 15 + kapky 8.
- Kola se počítají pro každého hráče zvlášť (`S.turns[tým]`), banner ukazuje „N. KOLO“. 1. vlastní kolo = jen pohyb, mezerník ukončí tah.
- **Obří dýně** (`pumpkin`, `ammo:3`): poloměr 72, poškození 62. Každé 3. vlastní kolo +1 kus (`S.ammo`), použitím se spotřebuje. `avail(tým,i)` říká, jestli jde zbraň vybrat.
- **Bonusy** `CRATES` (`S.crates`, `dropCrate`, `stepCrates`, `pickCrate`): jednou za kolo (když je na tahu hráč, který začínal) spadne semínko na chmýří, max 3 na mapě. Sebere ho kytka, která se ho dotkne. Výbuch ho zničí. Druhy: Životy (+35, až 150), Vyléčení (tým +20 do 100), Síla (další výstřel ×1,5, `S.boost`), Štít (další zásah poloviční, `f.shield`), Rychlé nohy (+80 pohybu), Nová zbraň (odemkne další), Dýně (+1 dýně). Každý druh má jiný tvar a barvu (`seedPath`).
- Lišta zbraní ukazuje poškození (`dmgText`, počítá se z `KIND`).
- **Odveta** (tlačítko v hlavičce během hry): na jednom PC potvrdí druhý hráč, online zprávy `rm` / `rmYes` / `rmNo`, novou hru spouští hostitel.

## Úpravy 2026-12-17
- Skok: `jump()` vx 2,8, vy -4,8. Ve vzduchu `phys()` přeleze malý schod (max 4 px na krok, 8 px za tick), takže skok do kopce už neodrazí kytku zpět.
- Pohyb `MOVE` 121.
- Odemykání počítá **odehraná** vlastní kola (`done = S.turns[t]-1`): „po 2 kolech“ = musíš dvakrát odehrát. Dýně po každých 3 odehraných kolech.
- Štít = 20 bodů (`f.shield`), pohlcuje poškození, dokud se nevyčerpá. Nový bonus Brnění (`armor`): +2 natrvalo (`f.armor`), každý zásah o 2 menší (min. 1).
- Bonus jde sebrat i zásahem: střela se o semínko zastaví a výbuch ho dá kytce, která je na tahu.

## Chibi grafika (2026-12-17)
- Postavy ve stylu kaktusu: růže, slunečnice, masožravka (Pepa, Gemini). Zdroje v projektových souborech `grafika/chibi/` (`<postava>_sheet_chibi.png` 6 řádků: klid 4, chůze 6, míření 3, zásah 3, smrt 6, skok 3; `<postava>_portret_chibi.png`).
- Atlasy: `python3 nastroje/build_chibi.py <složka se zdroji + kaktus_sprite_sheet_C_pouzity.png> assets/postavy`, JSON z `meta.json` jde do `CHAR_META`. Výšky ve hře `CHAR_H` (56 až 60 px). Při výměně obrázků zvyš `ASSET_V`.
- Týmy `SPECIES`: tým 0 růže + kaktus, tým 1 slunečnice + masožravka.
- Bonusy: `python3 nastroje/build_bonusy.py bonusy_sheet.png assets` udělá `assets/bonusy.webp` a vypíše `BONUS_META` (semínka, 3 náklony chmýří, záblesk 4 snímky). Kreslí `drawCrate()` přes `bimg()`; dokud se obrázek nenačte, kreslí se staré vektorové semínko.

## Ovládání
← → chůze, ↑ ↓ míření, Mezerník podržet = síla, Enter skok, 1 až 6 nebo Tab = zbraň (jen odemčené).

### Dotyk a myš (tablet, 2026-12-17)
- Sekce `// ====== DOTYK A MYŠ ======`. Tlačítka pod hrou (`#padL`: ◀ skok ▶, `#padR`: ▲ ▼ a velká Střela, podržet = síla, v 1. kole „Konec tahu“). Zapínají se v hlavičce **Dotyk: zap./vyp.** (uloží se v `kvetiny-touch`), na dotykovém zařízení zapnuté samo. Na výšku jsou tlačítka v řádku pod lištou zbraní.
- Táhnutí prstem nebo myší po hře = mířit na to místo (`aimAt` -> `TA`). `aimAssist()` převede cílový úhel na běžné vstupy (1 krok na otočení, pak ↑/↓), takže logika i online lockstep zůstávají beze změny. Tlačítka jen přidávají kódy kláves do `keys`.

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

## Textury map (2026-12-17)
- Zdroj: Pepův list z Gemini (5 sloupců: kopce, ostrovy, kanon, veze, jeskyne; nahoře textura země, dole horní okraj s trávou/kameny na černém pozadí).
- `nastroje/build_mapy.py` list rozřeže, okraje zprůhlední a uloží `assets/mapy.webp` + JSON pro `MAP_ART` v index.html.
- `paintTerrain()` bere barvu země z textury mapy (zrcadlené dlaždice 256 px, mírné ztmavení do hloubky) a na každý povrch kreslí horní okraj (`TOPK` = měřítko). Bez načteného obrázku se kreslí původní procedurální zemina.
- Pozadí map zatím chybí (čeká na grafiku).

## Pozadí map (2026-12-17)
- `assets/pozadi/<mapa>.webp` (1920×1080) z Pepových obrázků z Gemini: kopce, ostrovy, veze, jeskyne. Načítá se až při výběru mapy (`bgImg()`), pak se nekreslí kreslený les (LAY).
- Kaňon zatím obrázek nemá, používá kreslený les. Nové pozadí: přidat soubor a klíč do `BG_FILES`.

## Postavy, schopnosti, výběr (2026-12-17)
- 6 postav (`CHARS`): Růže +10 % poškození, Slunečnice +5 životů každý svůj tah, Masožravka si vyléčí 25 % způsobeného poškození, Kaktus 125 životů, Tulipán +25 % pohybu a delší skok, Bodlák brnění 3. Čísla se ladí přímo v `CHARS`.
- Každý hráč si v menu vybere postavu, celý jeho tým jsou tyto kytky. Online posílá host i host-hráč svou volbu (`hello.ch`, `start.ch`).
- Nové semínko Regenerace: +8 životů na začátku 3 dalších tahů týmu (`REGEN_HP`, `REGEN_T`), obrázek `assets/ikony/pytel.webp`.
- Ikony zbraní, zámek a jedovatý mrak z Pepových listů: `nastroje/build_ikony.py` -> `assets/ikony/*.webp`, `assets/mrak.webp` (`MRAK_META`). Tulipán a bodlák přidány do `nastroje/build_chibi.py`.

## Střely, efekty, hrob, nové mapy (2026-12-17)
- `nastroje/build_fx.py` -> `assets/fx.webp` + `FX_META`: střely (trn, bomba, semínko, lahvička, kapka, včela, dýně, kořen + rezervní), efekty po 4 snímcích (vyb, kys, zab, kour), hrob, duch, semínko Regenerace.
- Kreslení: `projSpr()` (střely), `fxAdd()`/`drawFxAnims()` (výbuch, cákanec, záblesk zásahu, kouř, duch po K.O.), hrob po animaci smrti. Bez načteného obrázku zůstává kreslení kódem.
- Nové mapy: Zasněžený les (`zima`, tvar jako kopce) a Krystalová jeskyně (`krystaly`, tvar jako jeskyně); zimní textury `assets/mapy_zima.webp` (build_mapy.py s parametry). Kaňon má pozadí.
- Zdroje přejmenované v /mnt/project-files/grafika/chibi/ (strely_sheet, efekty_sheet, hrob_duch, seminka_regen_srdce, mapy_zima_textury, pozadi_*).

## HUD v2 a logo (2026-12-17)
- Přepínač **HUD 1 / HUD 2** v hlavičce (uloží se v prohlížeči). HUD 2 = Pepův UI kit z Gemini (`nastroje/build_hud2.py` -> `assets/hud2.webp`, `HUD2_META`): liánový rám (zelení), růžový rám (růžoví), dřevěné cedulky, slunečnice kolem času, kulaté rámečky portrétů, dřevěná lišta zbraní (CSS `body.hud2`).
- Logo: vybráno `logo v2` (výraznější písmo, čitelné i v malé velikosti v hlavičce) -> `assets/logo.webp`.

## Hra proti počítači (2026-12-17)
- Sekce `// ====== POČÍTAČ ======`. V menu „Soupeř (hráč 2)“: člověk nebo počítač snadný / střední / těžký (`AI_LVL`: `ea`/`ep` = náhodná chyba úhlu a síly, `think` = prodleva). Jen na jednom PC (online se nepoužije).
- Počítač hraje za tým 1 a posílá do `tick()` stejné vstupy jako hráč (`aiInput`), pravidla platí stejně (odemykání, pohyb, 1. kolo jen pohyb).
- Výběr výstřelu: `aiSim` (kopie fyziky střely ze `stepProj` bez vedlejších účinků) projde zbraně × směr × úhel × síla, `aiBoom` odhadne poškození (vlastní tým velké minus, K.O. bonus), počítá i semínka, kořen, kyselý mrak a včely. Výpočet se rozkládá do více snímků (max 6 ms za tick). Když nic nevychází, popojde k nejbližšímu soupeři a zkusí to znovu.
- Odveta proti počítači začne novou hru hned.

## Statistiky na konci zápasu (2026-12-17)
- Sekce `// ====== STATISTIKY ======`. `stEv()` se volá na začátku `ev()` a jen sbírá události (fire, hurt, ko, crate, heal, turn, over) do `ST`; hru neovlivní, online je oba spočítají stejně. `stNew()` v `newGame()`.
- `hurt()` posílá do `ev('hurt',f,n,skutečně)` i skutečně ubrané životy (bez přebytku), statistika počítá to.
- Okno Konec bitvy (`#stats`, `stShow`): poškození soupeři, zásahy/výstřely, přesnost, vyřazení, nejlepší zásah (zbraň), oblíbená zbraň, zranil sám sebe, bonusy, vyléčeno; lepší hodnota žlutě. Hvězda zápasu = kytka s největším poškozením (+25 za K.O.), délka zápasu a počet kol.

## Hudba a zvuky podle zbraně (2026-12-17)
- Vše syntetizované přes Web Audio (žádné soubory, žádná cizí hudba).
- `sfx.fire(k)`: každá zbraň má vlastní výstřel (trn svist, bomba „puk“, kořen zapraštění, lahvička cinknutí, včely bzukot, dýně katapult). `sfx.boom(r,k)`: výbuch podle druhu (kapky syčí, kyselina tříštění skla, kořen praskání země, včela žihadlo, dýně velký hrom).
- `loops()` (volá se při kreslení): bzučení, dokud letí včely, a šumění, dokud prší kyselý déšť.
- Hudba `// ====== HUDBA ======`: vlastní generovaná skladba (C dur, 104 BPM, 8 taktů A+B, podklad, basa, arpeggio, melodie, bicí). Melodie se náhodně vymyslí jednou za načtení stránky. V menu a na konci bez bicích. Tlačítko **Hudba** v hlavičce (`kvetiny-mus`), Zvuk vypne vše.

## Tečkovaná trajektorie (2026-12-17)
- `drawTraj()` (volá `drawAim`, jen kreslení): tečky po skutečné dráze střely (gravitace zbraně + vítr), ale jen prvních `TRAJ_LEN` = 170 px, dál se musí odhadnout. Při nabíjení podle aktuální síly (bílé tečky), jinak podle síly `TRAJ_IDLE` = 50 % (barva týmu). Skončí u země. Nahradila původních 6 rovných teček.

## Náhodné události na mapě (2026-12-17)
- Sekce `// ====== NÁHODNÉ UDÁLOSTI NA MAPĚ ======`. Na začátku kola (spolu s bonusem), od `MEV_FROM` = 3. kola, s pravděpodobností `MEV_CHANCE` = 35 %. Jen přes `R()`, takže online stejné.
- `MAP_EVENTS`: **Tornádo** (Pepa: místo vichřice; `S.storm` = 2 tahy = celé kolo pro oba hráče, `S.tw` aktivní tah; vítr se v `tick()` mění podle čísla ticku `sin(tick*TORN_W+S.tph)*TORN_A`, max 18 m/s, sem a tam za ~1,7 s, takže se mění i během letu; vír `drawTornado()` a hučení jen kosmetika), **Padají šišky** (5× `cone`, rad 22, dmg 14), **Zemětřesení** (5 prasklin `carve`, kytky nadskočí), **Teplý déšť** (všichni +10 životů), **Hojnost** (2 bonusy navíc, i nad limit 3).
- Poškození z událostí se nepočítá do odemykání ani statistik (`p.ev` -> `S.noCredit`). Oznámení pod větroměrem (`V.mev`), zvuk `sfx.mapev`.
- Test: `__game.mapEvent(i)` spustí událost ručně.
- Grafika událostí (Pepa, Gemini): zdroje `grafika/chibi/udalosti_sheet.png` (4x4) a `udalosti_ikona_hojnost.png`, `python3 nastroje/build_udalosti.py <zdroje> assets` -> `assets/udalosti.webp` + `UD_META`. Kreslí `udd()`: tornádo 4 snímky (putuje po mapě od kraje ke kraji, vítr ho postrkuje, spodek plynule sleduje povrch terénu, jen vzhled), šiška 2 snímky, praskliny po zemětřesení (`V.cracks`), mráček se sluncem, kapky, cákanec a klíček nad kytkami při teplém dešti (`V.rainfx`), ikony událostí v oznámení. Bez obrázku zůstává kreslení kódem.



## Zničený terén

Vykopaná místa se kreslí do vlastní vrstvy `hcv` za terénem: tmavá hlína (u kyseliny tmavě zelená) jen tam, kde původně byla zem (`mask0`), takže díry jsou jasně vidět i na detailním pozadí. Okraj kráteru má tmavou spálenou hranu. Jen vzhled, herní logika (`mask`) beze změny. Kreslí `holeFill()` volaná z `carve()`.
