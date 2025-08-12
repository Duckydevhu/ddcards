1. lépés: A program elindítása és az első benyomások
Amikor először indítod el a programot, a főablak jelenik meg, két füllel: Gyűjtemények és Kvízek. Itt fogsz mindent beállítani.

A program az ablak bezárásakor nem áll le, hanem elbújik a rendszertálcára egy kis ikon formájában.  Bármikor rákattinthatsz, hogy ismét előhívd a beállításokat.

2. lépés: Gyűjtemény létrehozása (a tanulókártyákhoz)
Ha képeket, képleteket vagy összefoglalókat szeretnél megjeleníteni, ez a neked való rész.

Helyezd el a képeket! A legfontosabb, hogy a képeidet (pl. JPG, PNG) tedd be a program mappájában lévő kártyák mappába. Hozhatsz létre azon belül mappákat is, például Kémia képletek, Biológia ábrák.

Kattints az "Új gyűjtemény" gombra! A Gyűjtemények fülön találod meg.

Add meg a részleteket!

Gyűjtemény neve: Adj neki egy beszédes nevet, például "Állattan".

Mappa: Kattints a "Tallózás" gombra, és válaszd ki azt a mappát, ahol a képeid vannak (például a kártyák mappán belüli "Állattan" mappát).

Időköz (perc): Itt állíthatod be, milyen gyakran jelenjen meg egy kép. Ha beírsz 30-at, akkor félóránként fog felbukkanni egy kép.

Véletlen sorrend: Ha bepipálod, a program véletlenszerűen választ képet a mappádból. Ha üresen hagyod, akkor sorban halad végig a képeken.

Aktív: Pipáld be, hogy a gyűjteményt figyelembe vegye a program.

Nyomj a "Mentés" gombra! Ezzel kész is vagy!

3. lépés: Kvíz létrehozása (a kérdésekhez)
Ha inkább kérdés-felelet formájában gyakorolnál.

Kattints az "Új kvíz" gombra! A Kvízek fülön találod ezt a lehetőséget.

Add meg az alapbeállításokat! Adhatsz egy nevet a kvíznek (pl. "Földrajz"), beállíthatod az időközt és a sorrendet (véletlenszerű vagy sorrendben).

Kérdések hozzáadása: Itt egy új ablakban tudsz kérdéseket hozzáadni:

Kattints az "Új kérdés" gombra.

Írd be a kérdést.

Add meg a helyes választ.

Adj meg legalább egy rossz választ. Minél többet adsz meg, annál változatosabb lesz a kvíz.

Kattints a "Kérdés mentése" gombra.

CSV importálás: Ha sok kérdésed van, nyomd meg a "CSV import" gombot, és válaszd ki a fájlt. A CSV fájlban legyen kérdés, helyes_válasz és rossz_válasz_1 (vagy több) oszlop, pontosvesszővel elválasztva.

Kattints a "Kvíz mentése" gombra! Ezzel kész a kvíz!

4. lépés: A program indítása és használata
Miután elkészítetted a gyűjteményeket és kvízeket, már csak a start van hátra!

Ellenőrizd az aktivitást! Nézd meg a listában, hogy melyik gyűjtemény vagy kvíz mellett áll "Aktív" státusz.

Állítsd be a hangjelzést! Ha azt szeretnéd, hogy a felugró ablakok hanggal is jelezzenek, pipáld be a "Hangjelzés" négyzetet a főablak alján.

Kattints az "Indítás" gombra! Ez elindítja a háttérfolyamatokat. Ekkor az "Indítás" gomb inaktívvá válik, a "Leállítás" gomb pedig aktívvá.

És már mehet is! A program a beállított időközönként felugró ablakokkal tesztel téged. Amikor egy ilyen felbukkan, csak nézd át a képet, vagy válaszolj a kvízre, majd zárd be az ablakot.

Ha végeztél a tanulással, a "Leállítás" gombbal bármikor kikapcsolhatod a felugró ablakokat, anélkül, hogy bezárnád a programot. Így a beállításaid megmaradnak, és bármikor újra elindíthatod a rendszert.



---------------------
A CSV fájl szerkezete
A program a kvíz kérdéseit és válaszait egy pontosan meghatározott formátumú CSV fájlból tudja beolvasni. A lényeg, hogy a fájlban lévő adatok oszlopokba legyenek rendezve, pontosan a megadott neveken, és minden egyes sor egy-egy kérdést jelentsen.

A következő oszlopokat kell létrehoznod a táblázatban (a fejlécben pontosan így írd be őket, kis- és nagybetűkre is figyelj):

kérdés: Ez az oszlop tartalmazza a kvíz kérdését.

helyes_válasz: Ide írd be a kérdésre adott helyes választ.

rossz_válasz_1: Ez az oszlop tartalmazza az első helytelen választ.

rossz_válasz_2: Ide írd be a második helytelen választ.

rossz_válasz_3: Ez pedig a harmadik helytelen válasz.

Fontos tudni, hogy a programhoz legalább egy rossz válasz megadása kötelező. A rossz_válasz_1 oszlop kitöltése tehát elengedhetetlen a helyes importáláshoz. A többi rossz válasz oszlop opcionális.

Példa a CSV fájlra
A fájlban az oszlopokat pontosvesszővel (;) kell elválasztani. A lenti példa jól szemlélteti, hogyan is néz ki egy ilyen fájl.

kérdés;helyes_válasz;rossz_válasz_1;rossz_válasz_2;rossz_válasz_3
Mi Magyarország fővárosa?;Budapest;Debrecen;Szeged;Pécs
Hány nap van egy szökőévben?;366;365;364;363
Melyik a legnagyobb bolygó a Naprendszerben?;Jupiter;Mars;Föld;Szaturnusz
Fontos tudnivalók
A fájlt UTF-8 kódolással kell menteni, különben a magyar ékezetes karakterek (á, é, í, ó, ö, ő, ú, ü, ű) hibásan jelenhetnek meg.

Az oszlopok sorrendje nem számít, de a fejlécben lévő neveknek pontosan egyezniük kell a fent leírtakkal.

Ha egy rossz válasz oszlopot üresen hagysz, a program egyszerűen kihagyja azt, de legalább egy rossz választ meg kell adni minden kérdéshez.
