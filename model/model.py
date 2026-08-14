import math, json

# ---------- Skattemodell 2026 (estimat) ----------
def tax(gross):
    minstefradrag = min(0.46*gross, 95000)
    personfradrag = 114210
    alminnelig = max(0, gross - minstefradrag - personfradrag)*0.22
    trygde = gross*0.077
    # trinnskatt 2026 (2025-satser oppjustert ~4%)
    br = [(226000,318000,0.017),(318000,725000,0.04),(725000,980000,0.137),(980000,1467000,0.167),(1467000,10**9,0.177)]
    trinn = sum(max(0,min(gross,hi)-lo)*r for lo,hi,r in br)
    return alminnelig+trygde+trinn

# ---------- Boliglånsmodell (som sykepleierindeksen) ----------
SIFO = 16379      # SIFO + 30% buffer, per mnd (H1 2026)
FASTE = 5341      # faste utgifter inkl. strøm/felleskost, per mnd
RENTE = 0.0507    # SSB 10729, nye boliglån
def annuity_factor(r_annual, years=30):
    r = r_annual/12; n = years*12
    return (1-(1+r)**-n)/r

def max_loan(gross, rente=RENTE, student_debt=217500, other_debt=0, include_stress_floor=True):
    r_s = max(rente+0.03, 0.07)
    af = annuity_factor(r_s)
    base = gross/12 - tax(gross)/12 - SIFO - FASTE
    # rentefradrag 22% på stressrente hensyntas (som Eiendomsverdi)
    # L = af*(base + 0.22*L*r_s/12)  =>  L = af*base/(1-af*0.22*r_s/12)
    denom = 1 - af*0.22*r_s/12
    betjening = af*base/denom if base>0 else 0
    gjeldsgrad = 5*gross - student_debt - other_debt
    return max(0,min(betjening, gjeldsgrad)), betjening, gjeldsgrad

# Valider mot Eiendomsverdis sykepleier H1 2026
L,b,g = max_loan(732600)
print("SYKEPLEIER-VALIDERING: maks lån=%d (fasit 3 445 500), betjeningsevne=%d (fasit 3 982 000), gjeldsgrad=%d (fasit 3 445 500)"%(L,b,g))
print("skatt/mnd: %d (fasit ca 9 920 + fradrag => brutto skatt ca 15-16k)"%(tax(732600)/12))

# ---------- Byer: kalibrer lognormal mot indeksens ankerpunkter ----------
NURSE_BUDGET = 3445500
from statistics import NormalDist
N = NormalDist()
cities = {  # navn: (sykepleierindeks H1-2026, nødvendig inntekt for 10%)
 "Oslo": (0.033, 840000), "Asker/Bærum": (0.041, 830000), "Bergen": (0.129, 710000),
 "Trondheim": (0.376, 570000), "Stavanger m/omegn": (0.098, 730000),
 "Tromsø": (0.098, 730000), "Kristiansand": (0.411, 530000),
}
fits = {}
for c,(s,y10) in cities.items():
    B10 = max_loan(y10)[0]
    z1, z2 = N.inv_cdf(s), N.inv_cdf(0.10)
    l1, l2 = math.log(NURSE_BUDGET), math.log(B10)
    sigma = (l2-l1)/(z2-z1); mu = l1 - z1*sigma
    fits[c] = (mu,sigma)
    print("%-20s B10=%9d  mu=%.4f sigma=%.4f  median=%9d  mean=%9d"%(c,B10,mu,sigma,math.exp(mu),math.exp(mu+sigma**2/2)))

# Norge: anker = (29.3% ved 3 445 500) og snittpris 4 389 536
s = 0.293; z1 = N.inv_cdf(s); l1 = math.log(NURSE_BUDGET); target_mean = 4389536
# solve sigma: mean = exp(mu+sig^2/2), mu = l1 - z1*sig
best=None
for i in range(200000):
    sig = 0.05+i*0.00001
    mu = l1 - z1*sig
    m = math.exp(mu+sig*sig/2)
    if best is None or abs(m-target_mean)<best[0]: best=(abs(m-target_mean),mu,sig)
_,mu,sig = best
fits["Norge"]=(mu,sig)
print("%-20s mu=%.4f sigma=%.4f median=%d mean=%d"%("Norge",mu,sig,math.exp(mu),math.exp(mu+sig*sig/2)))

# Sanity: Oslo mean vs faktisk 6 126 887, Trondheim vs 3 920 559
print("\nSanity Oslo mean (faktisk 6.13M):", round(math.exp(fits['Oslo'][0]+fits['Oslo'][1]**2/2)))
print("Sanity Trondheim mean (faktisk 3.92M):", round(math.exp(fits['Trondheim'][0]+fits['Trondheim'][1]**2/2)))

# ---------- Yrker (SSB 11418, nov 2025, gj.sn. månedslønn / overtid) ----------
GROWTH = 732600/721200  # 222-gruppen: nov-2025 -> H1-2026
occs = [
 ("Sykepleiere og spesialsykepleiere (indeksreferansen)", 60100, 1500, True),
 ("Alle yrker", 62070, 1240, False),
 ("Sykepleiere", 58290, 1450, False),
 ("Spesialsykepleiere", 64770, 1880, False),
 ("Grunnskolelærere", 58370, 270, False),
 ("Førskole-/barnehagelærere", 52230, 270, False),
 ("Politibetjenter mv.", 64630, 3580, False),
 ("Butikkmedarbeidere", 41570, 220, False),
 ("Sivilingeniører (bygg og anlegg)", 81250, 1550, False),
 ("Programvareutviklere", 81050, 520, False),
 ("Allmennpraktiserende leger", 92260, 1480, False),
 ("Legespesialister", 109950, 4750, False),
 ("Elektrikere", 54460, 2470, False),
 ("Tømrere og snekkere", 48020, 670, False),
 ("Helsefagarbeidere", 50580, 810, False),
 ("Renholdere i bedrifter", 42350, 470, False),
 ("Lastebil- og trailersjåfører", 48950, 3340, False),
 ("Bussjåfører og trikkeførere", 47630, 1860, False),
 ("Servitører", 38370, 200, False),
 ("Frisører", 41340, 50, False),
 ("Jurister og advokater", 89920, 980, False),
 ("Finansanalytikere", 84480, 510, False),
 ("Administrerende direktører", 108510, 210, False),
]
def share(city, budget):
    mu,sg = fits[city]
    return N.cdf((math.log(max(budget,1))-mu)/sg)

print("\n%-52s %8s %10s %10s | %6s %6s %6s"%("Yrke","mnd-lønn","årsinnt-26","maks lån","Oslo","Bergen","Trhm"))
for name,ml,ot,is_ref in occs:
    Y = 732600 if is_ref else ml*12*GROWTH
    L = max_loan(Y)[0]
    print("%-52s %8d %10d %10d | %5.1f%% %5.1f%% %5.1f%%"%(name,ml,Y,L,100*share('Oslo',L),100*share('Bergen',L),100*share('Trondheim',L)))

# dump fits for JS
print("\nFITS_JS =", json.dumps({c:{"mu":round(m,5),"sigma":round(s,5)} for c,(m,s) in fits.items()}))

# FIX: Stavanger/Tromsø - bruk Bergens sigma + sykepleieranker
sigB = fits["Bergen"][1]
for c in ["Stavanger m/omegn","Tromsø"]:
    s = cities[c][0]
    mu = math.log(NURSE_BUDGET) - N.inv_cdf(s)*sigB
    fits[c] = (mu, sigB)
    print(c, "mu=%.5f sigma=%.5f median=%d mean=%d"%(mu,sigB,math.exp(mu),math.exp(mu+sigB**2/2)))
print("FITS_JS2 =", json.dumps({c:[round(m,5),round(s,5)] for c,(m,s) in fits.items()}, ensure_ascii=False))
