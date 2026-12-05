# Analiza Polinoamelor lui Semaev ($f_m$) și Auditarea Semnăturilor ECDSA (`secp256k1`)

Acest repository documentează analiza teoretică privind posibilele direcții de reducere a complexității pentru Problema Logaritmului Discret pe Curbe Eliptice (**ECDLP**) peste corpuri prime ($\mathbb{F}_p$), alături de un set de unelte Python pentru auditarea defensivă a semnăturilor ECDSA.

---

## 1. Rezumat: Unde ar putea exista o scurtătură / reducere de complexitate

În literatura academică (Semaev, Karabina, Huang–Kosters–Yeo, Gaudry, Petit), atacurile algebrice clasice de tip **Index Calculus** asupra curbelor eliptice de 256 de biți (`P-256`, `Curve25519`, `secp256k1`) se lovesc de zidul computațional al Bazelor Gröbner ($> 2^{128}$).

Pentru ca securitatea efectivă a acestor curbe să scadă de la $2^{128}$ în zona **$2^{64} - 2^{85}$** (afectând toate familiile de curbe simultan, indiferent de endomorfismul GLV), o eventuală optimizare descoperită prin căutare simbolică asistată de AI trebuie să vizeze una dintre următoarele **trei direcții matematice**:

### Direcția A: Evitarea Bazelor Gröbner prin Algebră Liniară Rară (*Last Fall Degree*)
- **Problema clasică:** Descompunerea unui punct țintă $R = aG + bQ$ în $m$ puncte dintr-o bază de factori $\mathcal{F}$ ($P_1 + \dots + P_m = R$) generează polinomul simetric al lui Semaev $f_{m+1}(X_1, \dots, X_m, x_R) = 0$. Rezolvarea sistemului cu algoritmii F4/F5 produce o explozie de polinoame intermediare.
- **Unde este posibila reducere:** Continuarea cercetărilor lui *Ming-Deh Huang, Michiel Kosters și Siu Lun Yeo* arată că idealurile generate de curbele eliptice au dependențe liniare ascunse (*syzygies*) care coboară *last fall degree* mult sub limita teoretică Macaulay. O schimbare de bază a monoamelor (birațională) care diagonalizează pe blocuri matricea Macaulay permite rezolvarea sistemului direct prin **algebră liniară rară (Block Wiedemann)**, eliminând Bazele Gröbner.

### Direcția B: Parametrizarea Algebrică a Bazei de Factori peste $\mathbb{F}_p$
- **Problema clasică:** Spre deosebire de corpurile extinse $\mathbb{F}_{p^n}$ (unde se aplică *Weil Descent*), pe un corp prim $\mathbb{F}_p$ mulțimea numerelor mici $\{0, 1, \dots, B\}$ nu are structură de sub-spațiu vectorial, iar polinomul ei de interpolare are gradul uriaș $|\mathcal{F}| \approx p^{1/m}$.
- **Unde este posibila reducere:** Înlocuirea bazei de factori „numere mici” cu imaginea unei **funcții raționale sau a unui polinom $\psi(t)$ de grad foarte mic** (grad 1–2) peste $\mathbb{F}_p$. Dacă substituția $X_i = \psi(t_i)$ în polinomul Semaev $f_4$ sau $f_5$ induce o factorizare sau o reducere a rangului, găsirea relațiilor devine polinomială.
- **Impactul asupra complexității:**
  - Pentru $m = 3$ ($f_4$): dimensiunea bazei de factori este $|\mathcal{F}| \approx 2^{256/3} \approx \mathbf{2^{85}}$.
  - Pentru $m = 4$ ($f_5$): dimensiunea bazei de factori este $|\mathcal{F}| \approx 2^{256/4} = \mathbf{2^{64}}$ (iar după filtrarea matricii rare — *Structured Gaussian Elimination* — costul total ajunge în intervalul **$2^{68} - 2^{80}$**).

### Direcția C: Reducerea prin Polinoame Simetrice Elementare $(e_1, e_2, e_3)$
Pe curba `secp256k1` ($y^2 = x^3 + 7$, unde $a = 0$), al treilea polinom Semaev se simplifică drastic folosind polinoamele simetrice elementare $e_1 = x_1+x_2+x_3$, $e_2 = x_1x_2+x_2x_3+x_3x_1$, $e_3 = x_1x_2x_3$:
$$e_2^2 - 4 e_1 e_3 - 28 e_1 \equiv 0 \pmod p \implies e_3 \equiv \frac{e_2^2 - 28 e_1}{4 e_1} \pmod p$$
- **Bariera actuală:** Deși $e_3$ este pur liniar și se calculează printr-o singură împărțire modulară, reducerea $\bmod p$ distribuie valorile lui $e_3$ uniform pe $[0, p-1]$, păstrând probabilitatea ca toate cele 3 rădăcini ale ecuației cubice $T^3 - e_1 T^2 + e_2 T - e_3 = 0$ să cadă în baza de factori la $O(p^{-1/3})$. Orice progres aici necesită o constrângere suplimentară care să lege numitorul $4e_1$ de numărătorul $e_2^2 - 28e_1$ înainte de reducerea modulară.

---

## 2. De ce este necesară tranziția la Post-Quantum (NIST IR 8547)
- Mărirea curbelor eliptice (`P-384`, `P-521`) doar amână problema (pentru $m=5$ pe 384 biți, $384/5 \approx 77$ biți).
- Algoritmii **Post-Quantum** (`ML-KEM` / FIPS 203 și `ML-DSA` / FIPS 204) se bazează pe rețele euclidiene (*Module-LWE*), eliminând complet structura de grup abelian și polinoamele de sumare.

---

## 3. Utilizare Scripturi

```bash
# Verificare rapidă și recuperare chei publice candidate (ecrecover)
python3 verify_ecdsa_fast.py

# Demonstrație matematică a polinomului Semaev f3 pe o curbă mică
python3 semaev_research_demo.py
```
