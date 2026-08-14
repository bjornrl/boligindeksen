# Boligindeksen

Sykepleierindeksen (Eiendom Norge / Eiendomsverdi) utvidet til 20+ yrker: hvor stor andel av
boligene i de største norske byene har et gitt yrke råd til?

## Innhold

| Sti | Hva |
| --- | --- |
| `public/index.html` | Hele nettsiden — én selvstendig fil med interaktive grafer (Chart.js fra CDN) |
| `model/model.py` | Modellen bak tallene: skatt 2026, maks boliglån og lognormal-tilpasning per by |
| `netlify.toml` | Netlify-konfigurasjon (publiserer `public/`, ingen byggesteg) |

## Modellen kort fortalt

- **Skatt (2026-estimat):** minstefradrag, personfradrag, 22 % alminnelig inntekt,
  7,7 % trygdeavgift og trinnskatt.
- **Maks boliglån:** som i sykepleierindeksen — laveste av betjeningsevne (SIFO-satser + 30 %
  buffer, faste utgifter, 30 års annuitet med 3 prosentpoeng stresstest, gulv på 7 %) og
  gjeldsgrad på 5 × brutto årsinntekt minus studiegjeld.
- **Boligfordeling:** en lognormal fordeling per by, kalibrert mot indeksens ankerpunkter
  (sykepleierens andel og inntekten som trengs for 10 % av boligene).
- **Lønnsdata:** SSB tabell 11418 (gjennomsnittlig månedslønn, november 2025), framskrevet til
  første halvår 2026.

Kjør modellen lokalt:

```bash
python3 model/model.py
```

Den skriver ut valideringen mot Eiendomsverdis sykepleiertall og `FITS_JS`-parametrene som
nettsiden bruker.

## Utvikling

Siden er ren HTML/CSS/JS uten byggesteg. Åpne `public/index.html` i en nettleser, eller:

```bash
python3 -m http.server -d public 8000
```

## Publisering

Hver push til `main` deployer automatisk til Netlify.

## Kilder

- [Eiendom Norge – Sykepleierindeksen 1. halvår 2026](https://eiendomnorge.no/getfile.php/1321426-1786362087/Bilder/Nyheter/2026/sykepleierindeks-1halv2026-v2.pdf)
- [SSB tabell 11418 – Månedslønn etter yrke](https://www.ssb.no/statbank/table/11418)

Tallene er estimater. Modellen gjenskaper sykepleierindeksens metode, men er ikke en offisiell
publikasjon fra Eiendom Norge eller Eiendomsverdi.
