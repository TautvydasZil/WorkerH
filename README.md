# Projekto „WorkerH“ Inžinerinis Projektas (1, 2 ir 3 laboratoriniai darbai)

**Modulis:** T120B165 Saityno taikomųjų programų projektavimas  
**Projekto pavadinimas:** „WorkerH“ — Darbuotojų darbo laiko, projektų užduočių valdymo ir atostogų apskaitos sistema  
**Darbo autorius:** Tautvydas Žilinskas  
**Darbą priėmė:** doc. prakt. Rasa Mažutienė, Lukas Navickas  
**Kaunas, 2026**

---

## Turinys
1. [Sprendžiamo uždavinio aprašymas ir duomenų modelis](#1-sprendžiamo-uždavinio-aprašymas-ir-duomenų-modelis)
2. [Sistemos architektūra ir UML diegimo diagrama](#2-sistemos-architektūra-ir-uml-diegimo-diagrama)
3. [Autentifikacija ir autorizacija — JWT ir RBAC (2 laboratorinis darbas)](#3-autentifikacija-ir-autorizacija--jwt-ir-rbac-2-laboratorinis-darbas)
4. [Naudotojo sąsajos projektas ir realizacija (3 laboratorinis darbas)](#4-naudotojo-sąsajos-projektas-ir-realizacija-3-laboratorinis-darbas)
5. [OpenAPI 3.0.3 specifikacija ir panaudojimo pavyzdžiai](#5-openapi-303-specifikacija-ir-panaudojimo-pavyzdžiai)
6. [Diegimas debesyje (Cloud Hosting) ir vietinis paleidimas](#6-diegimas-debesyje-cloud-hosting-ir-vietinis-paleidimas)
7. [Darbo išvados](#7-darbo-išvados)

---

## 1. Sprendžiamo uždavinio aprašymas ir duomenų modelis

### 1.1 Sistemos paskirtis
„WorkerH“ automatizuoja įmonės darbuotojų darbo laiko apskaitą, projektų ir jų užduočių vykdymo kontrolę bei atostogų ir nedarbingumo prašymų administravimą.

Taikomojoje srityje realizuotas griežtas trijų lygmenų hierarchinis `1:N` ryšys su URL apimties valdymu (*URL scoping*):

$$\text{Projektas (Project)} \xrightarrow{1:N} \text{Užduotis (Task)} \xrightarrow{1:N} \text{Darbo laikas (WorkHours)}$$

### 1.2 Funkciniai reikalavimai pagal roles (RBAC)
* **Svečias (neprisijungęs naudotojas):** gali prisijungti (`POST /api/auth/login`), užsiregistruoti naudojant gautą vadybininko arba administratoriaus pakvietimo nuorodą (`POST /api/auth/register?token=...`) bei inicijuoti slaptažodžio atkūrimą (`POST /api/auth/forgot-password`).
* **Darbuotojas (`worker`):** gali peržiūrėti aktyvius projektus ir užduotis, registruoti, redaguoti bei šalinti **tik savo** darbo laiko įrašus, teikti bei atšaukti atostogų ir nedarbingumo prašymus, atnaujinti savo profilį bei saugiai atsijungti (anuliuojant JWT žetonus).
* **Vadybininkas (`manager`):** turi visas darbuotojo teises ir papildomai gali kurti, redaguoti, užbaigti bei šalinti projektus ir užduotis, tvirtinti arba atmesti atostogų prašymus, peržiūrėti visų darbuotojų statistiką ir generuoti PDF ataskaitas bei kviesti darbuotojus/vadybininkus.
* **Administratorius (`admin`):** turi visas sistemos teises, įskaitant kvietimų siuntimą visoms rolėms bei naudotojų paskyrų aktyvavimą ir blokavimą.

### 1.3 Duomenų modelis (ER diagrama)

```mermaid
erDiagram
    PROJECT ||--o{ TASK : "turi užduotis (1:N)"
    TASK ||--o{ HOURS_LOGGED : "turi darbo laiko įrašus (1:N)"
    PROJECT ||--o{ HOURS_LOGGED : "priklauso projektui"
    USER ||--o{ HOURS_LOGGED : "registruoja"
    USER ||--o{ LEAVE_REQUEST : "pateikia"
    USER ||--o{ TOKEN_BLOCKLIST : "atšaukti JWT žetonai"

    PROJECT {
        int id PK
        string name
        float latitude
        float longitude
        string address
        boolean is_completed
        datetime created_at
    }
    TASK {
        int id PK
        int project_id FK
        string title
        string description
        string status
        datetime created_at
    }
    HOURS_LOGGED {
        int id PK
        int user_id FK
        int project_id FK
        int task_id FK
        date date
        float hours
        string start_time
        string end_time
        int lunch_break
        string notes
        datetime created_at
    }
    USER {
        int id PK
        string username
        string email
        string password_hash
        string first_name
        string last_name
        string role
        boolean is_active
    }
    LEAVE_REQUEST {
        int id PK
        int user_id FK
        string type
        date start_date
        date end_date
        string notes
        string status
    }
    TOKEN_BLOCKLIST {
        int id PK
        string jti UK
        string token_type
        int user_id FK
        datetime revoked_at
        datetime expires_at
    }
```

---

## 2. Sistemos architektūra ir UML diegimo diagrama

Sistema sudaryta iš dviejų aiškiai atskirtų dalių:
* **Serverio dalis (Back-End):** `Python 3.11 + Flask` REST API ([backend/app.py](backend/app.py)) su `PyJWT` žetonų tikrinimu ([backend/jwt_utils.py](backend/jwt_utils.py)), `SQLAlchemy` ORM modeliais ([backend/models.py](backend/models.py)) ir `SQLite` reliacine duomenų baze.
* **Kliento dalis (Front-End):** `Vue 3 + Vite` vieno puslapio aplikacija (SPA) ([frontend/src](frontend/src)) su `Axios` HTTP klientu, automatiniu `401` JWT atnaujinimo mechanizmu ([frontend/src/api.js](frontend/src/api.js)) ir pritaikyta mobiliems įrenginiams sąsaja.

Žemiau pateikta standartinė **UML 2.5 diegimo diagrama**, vaizduojanti realų debesų aplinkos diegimo variantą (Render / Cloud Linux):

![WorkerH UML 2.5 Diegimo diagrama](docs/uml-deployment.svg)

---

## 3. Autentifikacija ir autorizacija — JWT ir RBAC (2 laboratorinis darbas)

### 3.1 JWT žetono struktūra ir pasirašymas (`HS256`)
Autentifikacija realizuota bibliotekoje `PyJWT` faile [`backend/jwt_utils.py`](backend/jwt_utils.py). Kiekvienas žetonas susideda iš trijų Base64Url užkoduotų dalių: `Header.Payload.Signature`, pasirašomų simetriniu `HMAC-SHA256` (`HS256`) algoritmu naudojant aplinkos kintamąjį `JWT_SECRET_KEY` (arba `SECRET_KEY`).

Žetono turinyje (*Claims*) saugoma ši informacija:
```json
{
  "sub": "1",
  "user_id": 1,
  "username": "admin",
  "role": "admin",
  "type": "access",
  "jti": "c9f8b2a19d3e4f5082e1b7a941f0e32d",
  "iat": 1796025600,
  "exp": 1796026500
}
```
* **`sub` ir `user_id`:** identifikuoja naudotoją (naudojama nuosavybės patikroms).
* **`role`:** saugo vieną iš 3 rolių (`worker`, `manager`, `admin`), todėl dekoratoriai [`@admin_required`](backend/helpers.py) ir [`@manager_or_admin_required`](backend/helpers.py) teises patikrina tiesiogiai iš pasirašyto žetono.
* **`jti`:** unikalus žetono identifikatorius atšaukimui.
* **Kodėl neįmanoma suklastoti žetono:** pakeitus `role` ar `sub` laukus žetone be slapto `JWT_SECRET_KEY` rakto, `HS256` parašas nebeatitiks ir `jwt.decode()` išmes `InvalidTokenError` (`401 Unauthorized`).

### 3.2 Žetonų atnaujinimo (*Refresh Token Rotation*) ir atsijungimo strategija
1. **Access Token (15 min.):** trumpai galiojantis žetonas kiekvienai API užklausai (`Authorization: Bearer <token>` ir `HttpOnly; Secure; SameSite=Lax` slapukas).
2. **Refresh Token (7 d.):** ilgiau galiojantis žetonas, priimamas tik maršrute `POST /api/auth/refresh`.
3. **Rotacija:** iškvietus `/api/auth/refresh`, senasis `refresh_token` iškart įrašomas į DB lentelę [`TokenBlocklist`](backend/models.py) ir nebegali būti panaudotas antrą kartą (`401`), o naudotojui išduodama nauja pora. Kliento sąsajoje [`frontend/src/api.js`](frontend/src/api.js) perėmėjas (*interceptor*) automatiškai pagauna `401`, atnaujina žetoną ir pakartoja pradinę užklausą naudotojui net nepastebint.
4. **Atsijungimas (`POST /api/auth/logout`):** tiek `access_token`, tiek `refresh_token` `jti` identifikatoriai įrašomi į `TokenBlocklist`, o slapukai išvalomi (`clear_auth_cookies`). Pakartotinis kreipimasis su atsijungtu žetonu iškart grąžina `401 Unauthorized`.

### 3.3 Saugumo apsaugos
* **Slapukų vėliavėlės:** `access_token` ir `refresh_token` slapukai nustatomi su `httponly=True`, `secure=True` ir `samesite='Lax'`.
* **Registracija tik su pakvietimu:** registruotis (`POST /api/auth/register`) galima tik pateikus galiojantį vienkartinį administratoriaus arba vadybininko sugeneruotą pakvietimo žetoną (`Invite`), o rolė ir el. paštas paveldimi iš serverio pusėje saugomo pakvietimo.
* **IDOR (savininkystės) apsauga:** maršrutuose [`backend/routes/hours.py`](backend/routes/hours.py) ir [`backend/routes/leave.py`](backend/routes/leave.py) net ir prisijungęs darbuotojas negali peržiūrėti, keisti ar ištrinti kito darbuotojo įrašų (`entry.user_id != user.id -> 403 Forbidden`).
* **SQL injekcijų apsauga:** visos užklausos vykdomos parametrizuotai per `SQLAlchemy ORM`.

---

## 4. Naudotojo sąsajos projektas ir realizacija (3 laboratorinis darbas)

### 4.1 Naudotojo sąsajos wireframe projektai (Figma / SVG)
Prieš realizuojant sąsają buvo suprojektuoti trys pagrindinių langų wireframe maketai:

1. **Prisijungimo ir registracijos langai:**
   ![Wireframe 1 — Prisijungimas ir registracija](docs/wireframes/wireframe-1-auth.svg)
2. **Pagrindinis skydelis — Desktop (>768px) ir Mobile (≤768px Hamburger) prisitaikymas:**
   ![Wireframe 2 — Responsive Dashboard ir Hamburger meniu](docs/wireframes/wireframe-2-dashboard-responsive.svg)
3. **Trijų lygių hierarchijos (`Project → Task → WorkHours`) sąrašas ir modaliniai langai:**
   ![Wireframe 3 — Hierarchija ir Modalinis langas](docs/wireframes/wireframe-3-projects-modals.svg)

### 4.2 Realizuoti UI/UX reikalavimai
* **Atskiri `<header>`, `<main>`, `<footer>` sričių stiliai ([AppLayout.vue](frontend/src/components/AppLayout.vue)):**
  * *Header:* tamsiai mėlynas gradientas (`--header-bg`), horizontalios navigacijos tabletės su SVG ikonomis, aktyvaus puslapio būsena (`aria-current="page"`), prisijungusio naudotojo ir rolės ženkliukas bei tamsios temos perjungiklis.
  * *Content (`<main>`):* CSS Grid tinkleliu išdėstytos kortelės, lentelės, paieškos ir filtravimo juostos, hierarchiniai sąrašai bei formos.
  * *Footer:* tamsus `#0f172a` blokas su `3px` akcento linija, 3 stulpelių tinkleliu, animuotu žalios būsenos indikatoriumi, nuorodomis į Swagger UI / OpenAPI JSON ir modaliniu sistemos taisyklių langu.
* **Responsive išdėstymas ir Hamburger meniu (`768px` lūžio taškas):** kai ekrano plotis $\le 768\text{px}$, horizontalus viršutinis meniu paslepiamas ir atsiranda **Hamburger** mygtukas, atidarantis mobilųjį navigacijos stalčių, o 3 stulpelių tinkleliai persitvarko į 1–2 stulpelius.
* **Paveiksliukų prisitaikymas:** [`style.css`](frontend/src/style.css) aprašyta globali taisyklė `img { max-width: 100%; height: auto; display: block; }` kartu su `aspect-ratio`, pritaikyta [`workerh-hero.svg`](frontend/public/images/workerh-hero.svg) ir [`auth-illustration.svg`](frontend/public/images/auth-illustration.svg) iliustracijoms.
* **Modaliniai langai (`<dialog>`):** komponentai [`BaseModal.vue`](frontend/src/components/BaseModal.vue) ir [`ConfirmDialog.vue`](frontend/src/components/ConfirmDialog.vue) realizuoti su natyviu HTML `<dialog closedby="any">` elementu bei `showModal()` metodu (įskaitant `Escape` ir paspaudimo šalia uždarymą). Naudojami projektų, užduočių, darbo valandų kūrimui/redagavimui, projekto suvestinės bei darbo laiko apskaitos taisyklių peržiūrai. Naršyklės `alert()` nenaudojami — grįžtamajam ryšiui veikia [`ToastContainer.vue`](frontend/src/components/ToastContainer.vue).
* **Skirtingi įvesties elementų tipai (7 tipai):** `<input type="text">`, `<input type="email">`, `<input type="password">`, `<input type="number">`, `<input type="search">`, `<input type="date">`, `<input type="time">`, `<textarea>`, `<input type="radio">` (užduoties būsenos pasirinkimas), `<input type="checkbox">` (užbaigtumo / pietų varnelė) ir `<select>` (sąrašai).
* **Šriftai, SVG ikonos ir animacijos:** įkelti Google Fonts šriftai `Plus Jakarta Sans`, `Inter` ir `JetBrains Mono` ([frontend/index.html](frontend/index.html)); meniu ir veiksmuose panaudotos vektorinės SVG ikonos; įdiegtos CSS `@keyframes` sukimosi, modalų atsiradimo, pranešimų bei būsenos taško animacijos ir Vue `<Transition>` perėjimai.

---

## 5. OpenAPI 3.0.3 specifikacija ir panaudojimo pavyzdžiai

Pilna specifikacija pateikta faile [`backend/openapi.json`](backend/openapi.json) ir pasiekiama veikiančioje sistemoje per **Swagger UI (`/api/docs`)** bei `/api/openapi.json`.

### 5.1 15 privalomų hierarchinių REST API metodų suvestinė

| Lygmuo | HTTP Metodas | Maršrutas (URI) | Paskirtis | Kodai |
| :--- | :--- | :--- | :--- | :--- |
| **1. Projektas** | `GET` | `/api/projects` | Projektų sąrašas (puslapiavimas, filtravimas, `_links`) | `200`, `401` |
| **1. Projektas** | `GET` | `/api/projects/{project_id}` | Konkretus projektas pagal ID | `200`, `401`, `404` |
| **1. Projektas** | `POST` | `/api/projects` | Sukurti projektą (`manager`/`admin`) | `201`, `400`, `401`, `403`, `422` |
| **1. Projektas** | `PUT` | `/api/projects/{project_id}` | Atnaujinti projektą (`manager`/`admin`) | `200`, `400`, `401`, `403`, `404`, `422` |
| **1. Projektas** | `DELETE` | `/api/projects/{project_id}` | Ištrinti projektą (`manager`/`admin`) | `204`, `401`, `403`, `404` |
| **2. Užduotis** | `GET` | `/api/projects/{project_id}/tasks` | Projekto užduočių sąrašas (filtravimas pagal `status`) | `200`, `401`, `404` |
| **2. Užduotis** | `GET` | `/api/projects/{project_id}/tasks/{task_id}` | Konkreti projekto užduotis (URL scoping) | `200`, `401`, `404` |
| **2. Užduotis** | `POST` | `/api/projects/{project_id}/tasks` | Sukurti užduotį projekte (`manager`/`admin`) | `201`, `400`, `401`, `403`, `404`, `422` |
| **2. Užduotis** | `PUT` | `/api/projects/{project_id}/tasks/{task_id}` | Atnaujinti užduotį projekte | `200`, `400`, `401`, `403`, `404`, `422` |
| **2. Užduotis** | `DELETE` | `/api/projects/{project_id}/tasks/{task_id}` | Ištrinti užduotį projekte | `204`, `401`, `403`, `404` |
| **3. Darbo laikas** | `GET` | `/api/projects/{project_id}/tasks/{task_id}/hours` | Užduoties darbo valandų sąrašas | `200`, `401`, `404` |
| **3. Darbo laikas** | `GET` | `/api/projects/{project_id}/tasks/{task_id}/hours/{entry_id}` | Konkretus laiko įrašas (savininkas arba `manager`/`admin`) | `200`, `401`, `403`, `404` |
| **3. Darbo laikas** | `POST` | `/api/projects/{project_id}/tasks/{task_id}/hours` | Pridėti darbo valandas užduočiai | `201`, `400`, `401`, `404`, `422` |
| **3. Darbo laikas** | `PUT` | `/api/projects/{project_id}/tasks/{task_id}/hours/{entry_id}` | Redaguoti darbo valandas | `200`, `400`, `401`, `403`, `404`, `422` |
| **3. Darbo laikas** | `DELETE` | `/api/projects/{project_id}/tasks/{task_id}/hours/{entry_id}` | Ištrinti darbo valandas | `204`, `401`, `403`, `404` |

Papildomas sudėtinis 3 esybių resursas: `GET /api/projects/{project_id}/summary` (`200 OK`, sujungia `Project` + `Task` + `HoursLogged`).

### 5.2 JWT Autentifikacijos API metodai

| HTTP Metodas | Maršrutas | Paskirtis | Kodai |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Registracija su galiojančiu pakvietimo žetonu | `201`, `400`, `409`, `422` |
| `POST` | `/api/auth/login` | Prisijungimas (išduoda Access + Refresh JWT) | `200`, `400`, `401`, `403` |
| `POST` | `/api/auth/refresh` | Žetonų atnaujinimas su Refresh rotacija | `200`, `401`, `403` |
| `POST` | `/api/auth/logout` | Atsijungimas (žetonai įrašomi į `TokenBlocklist`) | `200` |
| `GET` | `/api/auth/me` | Prisijungusio naudotojo profilis pagal JWT | `200`, `401` |

### 5.3 Užklausų pavyzdžiai

#### Prisijungimas ir JWT gavimas (`POST /api/auth/login` → `200 OK`)
* **Užklausa:**
```json
{ "username": "admin", "password": "admin123" }
```
* **Atsakymas (`200 OK`, `Set-Cookie: access_token=...; HttpOnly; Secure`):**
```json
{
  "id": 1,
  "username": "admin",
  "role": "admin",
  "token_type": "Bearer",
  "expires_in": 900,
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "claims": { "sub": "1", "role": "admin", "username": "admin" }
}
```

#### Hierarchinis 3 lygmens įrašo sukūrimas (`POST /api/projects/1/tasks/1/hours` → `201 Created`)
* **Antraštė:** `Authorization: Bearer <access_token>`
* **Užklausa:**
```json
{
  "date": "2026-10-16",
  "start_time": "08:00",
  "end_time": "17:00",
  "lunch_break": 60,
  "notes": "Sumontuotos paskirstymo dėžutės"
}
```
* **Klaidų pavyzdžiai:**
  * `GET /api/projects/1/tasks/999999` → `404 Not Found` (`"Užduotis šiame projekte nerasta"`).
  * `POST /api/projects` su `role="worker"` JWT → `403 Forbidden` (`"Prieiga uždrausta (reikalinga manager arba admin rolė)"`).
  * `POST /api/projects/1/tasks/1/hours` su `start_time: "17:00", end_time: "08:00"` → `422 Unprocessable Entity`.

---

## 6. Diegimas debesyje (Cloud Hosting) ir vietinis paleidimas

### 6.1 Publikavimas debesyje (Render.com)
Projektas paruoštas tiesioginiam diegimui iš GitHub saugyklos:
1. **Render Blueprint ([`render.yaml`](render.yaml)):** sukuria dvi atskiras paslaugas debesyje:
   * **Backend (`workerh-api`):** Python Web Service su `gunicorn --bind 0.0.0.0:$PORT wsgi:app` ir automatiškai sugeneruotais `SECRET_KEY` / `JWT_SECRET_KEY`.
   * **Frontend (`workerh-web`):** Static Site (`npm ci && npm run build`, `dist/`) su SPA rewrite taisykle `/* -> /index.html` ir `VITE_API_BASE` nuoroda į API.

### 6.2 Vietinis paleidimas ir automatinis testavimas
* **Paleisti visą programą (Windows):** paleiskite [`start.bat`](start.bat) (sukuria `venv`, užpildo DB, patikrina testus, paleidžia `localhost:5173` ir `localhost:5000`).
* **Automatinis 1 ir 2 lab. darbų testų rinkinys (~0.6 s):**
  ```powershell
  $env:PYTHONIOENCODING='utf-8'; .\backend\venv\Scripts\python.exe .\backend\demo_test.py
  ```
* **Postman kolekcija:** [`postman/WorkerH_API.postman_collection.json`](postman/WorkerH_API.postman_collection.json) (automatiškai išsaugo gautus `access_token` ir `refresh_token` ir patikrina visus scenarijus).
* **Testiniai prisijungimai:** `admin / admin123`, `vadybininkas / vadyba123`, `jonas / darbas123`.

---

## 7. Darbo išvados

1. **Įgyvendinta trijų lygių REST API sąsaja (`Project → Task → WorkHours`) ir OpenAPI 3.0.3 dokumentacija:** tai leido griežtai atskirti išteklių hierarchiją URL lygmenyje ir užtikrinti, kad netinkamas tėvinio bei vaikinio resurso derinys visada grąžintų tikslų `404` statusą be vidinių duomenų bazės klaidų (`500`).
2. **Realizuota JWT autentifikacija (`HS256`) su Refresh žetonų rotacija ir `TokenBlocklist` atšaukimu:** naudotojo rolės ir ID saugojimas pasirašytame žetone pašalino poreikį kiekvienoje užklausoje kurti sesijos būseną serverio atmintyje (*stateless*), o žetonų rotacija bei atšaukimas atsijungus užkirto kelią pakartotiniam pavogto ar pasenusio žetono panaudojimui.
3. **Įdiegta trijų rolių (`worker`, `manager`, `admin`) ir savininkystės autorizacija:** serverio pusėje patikrinus tiek rolę žetone, tiek įrašo `user_id`, užkirstas kelias neleistinam kitų darbuotojų įrašų keitimui (IDOR) bei registracijai be administratoriaus arba vadybininko pakvietimo.
4. **Sukurta prisitaikanti (*responsive*) Vue 3 naudotojo sąsaja su natyviais `<dialog>` modalais ir 7 tipų įvesties valdikliais:** atskiras `<header>`, `<main>` ir `<footer>` apipavidalinimas, `768px` lūžio taškas su Hamburger meniu bei automatinis `401` žetono atnaujinimo perėmėjas užtikrino sklandų visų trijų hierarchinių objektų CRUD valdymą tiek staliniuose kompiuteriuose, tiek mobiliuosiuose įrenginiuose.
5. **Paruošta debesų infrastruktūra (`render.yaml`):** projektas gali būti iškart publikuotas į atskirus Backend ir Frontend debesų mazgus tiesiogiai iš GitHub saugyklos be papildomų kodo keitimų.
