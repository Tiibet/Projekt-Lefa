import io
import os
import sys
import subprocess
from collections import deque


# 1. Automaatne teekide paigaldus (ei käivitata pakitud .exe sees)
def paigalda_kui_puudu(moodul, paketi_nimi=None):
    if paketi_nimi is None:
        paketi_nimi = moodul
    try:
        __import__(moodul)
    except ModuleNotFoundError:
        print(f"Paigaldan vajaliku teegi ({paketi_nimi})...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", paketi_nimi])


if not getattr(sys, "frozen", False):
    paigalda_kui_puudu("FreeSimpleGUI")
    paigalda_kui_puudu("PIL", "Pillow")

from PIL import Image
import FreeSimpleGUI as sg


# 2. Skripti kausta tuvastamine (töötab nii tavalise .py kui PyInstaller .exe puhul)
if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    SKRIPTI_KAUST = sys._MEIPASS
else:
    SKRIPTI_KAUST = os.path.dirname(os.path.abspath(__file__))

# Ühtne pildikaardi mõõt (pikslites)
PILT_LAIUS = 76
PILT_KORGUS = 104


def leia_pildifail(failinimi):
    """Otsib pildifaili skripti kaustast tõstutundetult erinevate laienditega."""
    alus = os.path.splitext(failinimi)[0].lower()
    lubatud = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
    try:
        failid = os.listdir(SKRIPTI_KAUST)
    except OSError:
        return None

    for f in failid:
        nimi, laiend = os.path.splitext(f)
        if nimi.lower() == alus and laiend.lower() in lubatud:
            return os.path.join(SKRIPTI_KAUST, f)
    return None


def lae_nupu_pilt(failinimi, laius=PILT_LAIUS, korgus=PILT_KORGUS, marginaal=7):
    """Eemaldab ääretausta, lõikab tühjad servad maha ja asetab pudeli ühtlasele valgele taustale."""
    failitee = leia_pildifail(failinimi)
    if not failitee:
        return None
    try:
        resample = getattr(Image, "Resampling", Image).LANCZOS
        with Image.open(failitee) as img:
            pilt = img.convert("RGBA")
            if max(pilt.size) > 240:
                pilt.thumbnail((240, 240), resample)

        w, h = pilt.size
        pix = pilt.load()

        # Taustavärvi tuvastus nurkadest (mediaan)
        nurgad = [pix[0, 0], pix[w - 1, 0], pix[0, h - 1], pix[w - 1, h - 1]]
        bg_r = sorted(c[0] for c in nurgad)[1]
        bg_g = sorted(c[1] for c in nurgad)[1]
        bg_b = sorted(c[2] for c in nurgad)[1]

        tol = 20
        visited = bytearray(w * h)
        q = deque()

        def on_taust(x, y):
            r, g, b, a = pix[x, y]
            if a < 15:
                return True
            return (
                abs(r - bg_r) <= tol
                and abs(g - bg_g) <= tol
                and abs(b - bg_b) <= tol
            )

        for x in range(w):
            if on_taust(x, 0):
                visited[x] = 1
                q.append((x, 0))
            idx_b = (h - 1) * w + x
            if not visited[idx_b] and on_taust(x, h - 1):
                visited[idx_b] = 1
                q.append((x, h - 1))
        for y in range(h):
            idx_l = y * w
            if not visited[idx_l] and on_taust(0, y):
                visited[idx_l] = 1
                q.append((0, y))
            idx_r = y * w + (w - 1)
            if not visited[idx_r] and on_taust(w - 1, y):
                visited[idx_r] = 1
                q.append((w - 1, y))

        while q:
            cx, cy = q.popleft()
            if cx > 0:
                ni = cy * w + (cx - 1)
                if not visited[ni] and on_taust(cx - 1, cy):
                    visited[ni] = 1
                    q.append((cx - 1, cy))
            if cx + 1 < w:
                ni = cy * w + (cx + 1)
                if not visited[ni] and on_taust(cx + 1, cy):
                    visited[ni] = 1
                    q.append((cx + 1, cy))
            if cy > 0:
                ni = (cy - 1) * w + cx
                if not visited[ni] and on_taust(cx, cy - 1):
                    visited[ni] = 1
                    q.append((cx, cy - 1))
            if cy + 1 < h:
                ni = (cy + 1) * w + cx
                if not visited[ni] and on_taust(cx, cy + 1):
                    visited[ni] = 1
                    q.append((cx, cy + 1))

        on_hallikas = (bg_r + bg_g + bg_b) / 3.0 < 252
        for y in range(h):
            row_off = y * w
            for x in range(w):
                if visited[row_off + x]:
                    pix[x, y] = (255, 255, 255, 0)
                elif on_hallikas:
                    r, g, b, _ = pix[x, y]
                    if abs(r - bg_r) <= 36 and abs(g - bg_g) <= 36 and abs(b - bg_b) <= 36:
                        if (
                            (x > 0 and visited[row_off + x - 1])
                            or (x + 1 < w and visited[row_off + x + 1])
                            or (y > 0 and visited[row_off - w + x])
                            or (y + 1 < h and visited[row_off + w + x])
                        ):
                            pix[x, y] = (255, 255, 255, 0)

        bbox = pilt.getbbox()
        if bbox:
            pilt = pilt.crop(bbox)

        max_w = laius - 2 * marginaal
        max_h = korgus - 2 * marginaal
        skaala = min(max_w / pilt.width, max_h / pilt.height)
        uus_w = max(1, int(round(pilt.width * skaala)))
        uus_h = max(1, int(round(pilt.height * skaala)))
        pilt = pilt.resize((uus_w, uus_h), resample)

        taust = Image.new("RGBA", (laius, korgus), (255, 255, 255, 255))
        taust.paste(pilt, ((laius - uus_w) // 2, (korgus - uus_h) // 2), pilt)

        puhver = io.BytesIO()
        taust.save(puhver, format="PNG")
        return puhver.getvalue()
    except Exception:
        return None


# Ühtne tume värvipalett
TAUST_BG = "#0f2933"
PANEEL_BG = "#163845"
TABEL_PAIS = "#1f4e5f"
TABEL_RIDA_1 = "#163845"
TABEL_RIDA_2 = "#112d38"
AKTSENT_KULD = "#ffd54f"
SILDI_TAUST = "#f1f5f7"

sg.LOOK_AND_FEEL_TABLE["AlkoDark"] = {
    "BACKGROUND": TAUST_BG,
    "TEXT": "#ecf4f6",
    "INPUT": "#f5f8fa",
    "TEXT_INPUT": "#102027",
    "SCROLL": TABEL_PAIS,
    "BUTTON": ("#ffffff", "#265566"),
    "PROGRESS": (AKTSENT_KULD, PANEEL_BG),
    "BORDER": 1,
    "SLIDER_DEPTH": 0,
    "PROGRESS_DEPTH": 0,
}
sg.theme("AlkoDark")

EELMAARATUD_JOOGID = [
    {"nimi": "Viin", "fail": "viin.png", "kogus": 500, "kraad": 40.0, "hind": 7.79},
    {"nimi": "Rumm", "fail": "rumm.png", "kogus": 700, "kraad": 37.5, "hind": 22.99},
    {"nimi": "Vein", "fail": "vein.png", "kogus": 750, "kraad": 11.5, "hind": 6.50},
    {"nimi": "Õlu", "fail": "õlu.png", "kogus": 330, "kraad": 4.7, "hind": 1.29},
    {"nimi": "Longero", "fail": "longero.png", "kogus": 330, "kraad": 5.5, "hind": 1.59},
    {"nimi": "Liköör", "fail": "liköör.png", "kogus": 500, "kraad": 16.0, "hind": 9.99},
    {"nimi": "Viski", "fail": "viski.png", "kogus": 500, "kraad": 40.0, "hind": 21.69},
    {"nimi": "Džinn", "fail": "džinn.png", "kogus": 500, "kraad": 40.0, "hind": 14.99},
    {"nimi": "Siider", "fail": "siider.png", "kogus": 500, "kraad": 4.5, "hind": 1.69},
]

# Loome 9 ühesuurust puhast valget joogikaarti ühte ritta
jookide_kaardid = []
preset_kaart = {}
sildi_votmed = []

for idx, jook in enumerate(EELMAARATUD_JOOGID):
    pildi_andmed = lae_nupu_pilt(jook["fail"])
    nupu_voti = f"-PRESET_BTN_{idx}-"
    teksti_voti = f"-PRESET_TXT_{idx}-"
    preset_kaart[nupu_voti] = (idx, jook)
    preset_kaart[teksti_voti] = (idx, jook)
    sildi_votmed.append(teksti_voti)

    algne_silt_bg = AKTSENT_KULD if idx == 0 else SILDI_TAUST

    kaart = sg.Column(
        [
            [
                sg.Button(
                    "" if pildi_andmed else jook["nimi"],
                    image_data=pildi_andmed,
                    key=nupu_voti,
                    size=(8, 5) if pildi_andmed is None else (None, None),
                    pad=(0, 0),
                    border_width=0,
                    button_color=("#102027", "#ffffff"),
                    mouseover_colors=("#102027", "#ffffff"),
                    tooltip=f"{jook['nimi']} ({jook['kogus']} ml, {jook['kraad']}%, {jook['hind']:.2f} €)",
                )
            ],
            [
                sg.Text(
                    jook["nimi"],
                    key=teksti_voti,
                    enable_events=True,
                    font=("Segoe UI", 9, "bold"),
                    text_color="#102027",
                    background_color=algne_silt_bg,
                    justification="center",
                    expand_x=True,
                    pad=(0, 0),
                )
            ],
        ],
        element_justification="center",
        pad=(4, 6),
        background_color="#ffffff",
    )
    jookide_kaardid.append(kaart)

veerud = [
    "#",
    "Nimetus",
    "Tk",
    "Ühe maht (ml)",
    "Kokku (ml)",
    "Kraad (%)",
    "Koguhind (€)",
    "Puhas alko (ml)",
    "1 ml hind (€)",
]
veeru_laiused = [4, 15, 5, 14, 12, 10, 13, 15, 14]

joogid_nimekiri = []
aktiivne_idx = 0
esimene = EELMAARATUD_JOOGID[0]

layout = [
    [
        sg.Text(
            "Alkoholi hinna ja kanguse võrdleja",
            font=("Segoe UI", 16, "bold"),
            text_color="#ffffff",
            pad=((4, 0), (4, 8)),
        )
    ],
    [
        sg.Frame(
            "Vali jook (klõpsa eeltäitmiseks)",
            [
                [
                    sg.Column(
                        [jookide_kaardid],
                        background_color=PANEEL_BG,
                        element_justification="center",
                        pad=(4, 4),
                    )
                ]
            ],
            background_color=PANEEL_BG,
            title_color="#b2dfdb",
            font=("Segoe UI", 10, "bold"),
            element_justification="center",
            expand_x=True,
            pad=(4, (0, 8)),
        )
    ],
    [
        sg.Frame(
            "Sisesta või muuda andmeid",
            [
                [
                    sg.Text("Nimetus:", size=(13, 1), background_color=PANEEL_BG),
                    sg.Input(
                        key="-NIMI-",
                        size=(20, 1),
                        default_text=esimene["nimi"],
                        font=("Segoe UI", 10),
                    ),
                    sg.Text("Kogus (tk):", size=(10, 1), background_color=PANEEL_BG, pad=((16, 4), 4)),
                    sg.Spin(
                        values=list(range(1, 101)),
                        initial_value=1,
                        key="-TK-",
                        size=(5, 1),
                        enable_events=True,
                        font=("Segoe UI", 10),
                    ),
                    sg.Checkbox(
                        "Hind on ühe tk kohta",
                        default=True,
                        key="-YHIKUHIND-",
                        enable_events=True,
                        background_color=PANEEL_BG,
                        pad=((16, 4), 4),
                    ),
                ],
                [
                    sg.Text("Pudeli maht (ml):", size=(13, 1), background_color=PANEEL_BG),
                    sg.Input(
                        key="-KOGUS-",
                        size=(9, 1),
                        default_text=str(esimene["kogus"]),
                        enable_events=True,
                        font=("Segoe UI", 10),
                    ),
                    sg.Text("Kraad (%):", size=(9, 1), background_color=PANEEL_BG, pad=((16, 4), 4)),
                    sg.Input(
                        key="-KRAAD-",
                        size=(7, 1),
                        default_text=str(esimene["kraad"]),
                        enable_events=True,
                        font=("Segoe UI", 10),
                    ),
                    sg.Text("Hind (€):", size=(8, 1), background_color=PANEEL_BG, pad=((16, 4), 4)),
                    sg.Input(
                        key="-HIND-",
                        size=(8, 1),
                        default_text=f"{esimene['hind']:.2f}",
                        enable_events=True,
                        font=("Segoe UI", 10),
                    ),
                    sg.Push(background_color=PANEEL_BG),
                    sg.Button(
                        "Lisa nimekirja",
                        bind_return_key=True,
                        button_color=("white", "#2e7d32"),
                        font=("Segoe UI", 10, "bold"),
                        size=(14, 1),
                        pad=((12, 6), 4),
                    ),
                ],
                [
                    sg.Text(
                        "",
                        key="-EELVAADE-",
                        font=("Segoe UI", 9, "italic"),
                        text_color="#b2dfdb",
                        background_color=PANEEL_BG,
                        pad=(6, (6, 4)),
                    )
                ],
            ],
            background_color=PANEEL_BG,
            title_color="#b2dfdb",
            font=("Segoe UI", 10, "bold"),
            expand_x=True,
            pad=(4, (0, 8)),
        )
    ],
    [
        sg.Table(
            values=[],
            headings=veerud,
            col_widths=veeru_laiused,
            auto_size_columns=False,
            justification="right",
            num_rows=7,
            row_height=26,
            key="-TABEL-",
            select_mode=sg.TABLE_SELECT_MODE_BROWSE,
            enable_events=True,
            header_background_color=TABEL_PAIS,
            header_text_color="#ffffff",
            background_color=TABEL_RIDA_1,
            alternating_row_color=TABEL_RIDA_2,
            text_color="#ffffff",
            selected_row_colors=("#102027", "#80cbc4"),
            font=("Segoe UI", 10),
            expand_x=True,
            expand_y=True,
            pad=(4, (0, 6)),
        )
    ],
    [
        sg.Text(
            "Lisa jooke tabelisse, et näha soodsaimat valikut.",
            key="-SOODSAIM-",
            font=("Segoe UI", 11, "bold"),
            text_color=AKTSENT_KULD,
            pad=(6, (2, 6)),
        )
    ],
    [
        sg.Button("Järjesta soodsaima järgi", font=("Segoe UI", 9, "bold"), pad=(4, 4)),
        sg.Push(),
        sg.Button(
            "Kustuta valitud",
            button_color=("white", "#c62828"),
            font=("Segoe UI", 9, "bold"),
            pad=(4, 4),
        ),
        sg.Button("Tühjenda tabel", font=("Segoe UI", 9), pad=(4, 4)),
        sg.Button("Sulge", font=("Segoe UI", 9), pad=(4, 4)),
    ],
]

aken = sg.Window(
    "Alko Kalkulaator",
    layout,
    finalize=True,
    resizable=True,
    margins=(12, 10),
)


def margi_aktiivne_kaart(uus_idx):
    """Tõstab valitud joogikaardi sildi kuldselt esile."""
    global aktiivne_idx
    if 0 <= aktiivne_idx < len(sildi_votmed):
        aken[sildi_votmed[aktiivne_idx]].update(background_color=SILDI_TAUST)
    if 0 <= uus_idx < len(sildi_votmed):
        aken[sildi_votmed[uus_idx]].update(background_color=AKTSENT_KULD)
    aktiivne_idx = uus_idx


def parsi_sisendid(tk_val, kogus_val, kraad_val, hind_val, on_yhikuhind):
    """Kontrollib sisendeid ja tagastab arvutatud tulemused või veateate."""
    try:
        tk = int(str(tk_val).strip())
        yksik_ml = float(str(kogus_val).strip().replace(",", "."))
        kraad = float(str(kraad_val).strip().replace(",", "."))
        sisestatud_hind = float(str(hind_val).strip().replace(",", "."))
    except ValueError:
        return None, "Palun sisesta korrektsed numbrid!"

    if tk <= 0 or yksik_ml <= 0:
        return None, "Kogus (tk) ja pudeli maht peavad olema suuremad kui 0!"
    if kraad <= 0 or kraad > 100:
        return None, "Kraad peab olema vahemikus 0 kuni 100%!"
    if sisestatud_hind < 0:
        return None, "Hind ei saa olla negatiivne!"

    kogu_ml = yksik_ml * tk
    koguhind = sisestatud_hind * tk if on_yhikuhind else sisestatud_hind
    puhas_alko = kogu_ml * kraad / 100.0
    hind_ml = koguhind / puhas_alko

    return {
        "tk": tk,
        "yksik_ml": yksik_ml,
        "kogu_ml": kogu_ml,
        "kraad": kraad,
        "koguhind": koguhind,
        "puhas_alko": puhas_alko,
        "hind_ml": hind_ml,
    }, None


def uuenda_eelvaade(tk_val, kogus_val, kraad_val, hind_val, on_yhikuhind):
    andmed, viga = parsi_sisendid(tk_val, kogus_val, kraad_val, hind_val, on_yhikuhind)
    if viga:
        aken["-EELVAADE-"].update("Eelvaade: sisesta korrektsed andmed")
        return

    aken["-EELVAADE-"].update(
        f"Eelvaade: {andmed['tk']} × {andmed['yksik_ml']:.0f} ml = {andmed['kogu_ml']:.0f} ml  |  "
        f"Koguhind: {andmed['koguhind']:.2f} €  |  "
        f"Puhas alko: {andmed['puhas_alko']:.2f} ml  |  "
        f"1 ml hind: {andmed['hind_ml']:.4f} €"
    )


def uuenda_vaade():
    """Uuendab tabeli read, värvib soodsaima(d) rea(d) ja kuvab kokkuvõtte."""
    if not joogid_nimekiri:
        aken["-TABEL-"].update(values=[], row_colors=[])
        aken["-SOODSAIM-"].update("Lisa jooke tabelisse, et näha soodsaimat valikut.")
        return

    min_hind = min(j["hind_ml"] for j in joogid_nimekiri)
    tabeli_read = []
    rea_varvid = []
    parimad_nimed = []

    for idx, j in enumerate(joogid_nimekiri):
        tabeli_read.append([
            idx + 1,
            j["nimi"],
            j["tk"],
            f"{j['yksik_ml']:.0f}",
            f"{j['kogu_ml']:.0f}",
            f"{j['kraad']:.1f}",
            f"{j['koguhind']:.2f}",
            f"{j['puhas_alko']:.2f}",
            f"{j['hind_ml']:.4f}",
        ])
        if abs(j["hind_ml"] - min_hind) < 1e-9:
            rea_varvid.append((idx, "#102027", AKTSENT_KULD))
            parimad_nimed.append(j["nimi"])

    aken["-TABEL-"].update(values=tabeli_read, row_colors=rea_varvid)

    nimed_tekst = ", ".join(dict.fromkeys(parimad_nimed))
    aken["-SOODSAIM-"].update(
        f"🏆 Soodsaim valik: {nimed_tekst} "
        f"({min_hind:.4f} € / 1 ml  |  {min_hind * 100:.2f} € / 100 ml puhast alkoholi)"
    )


# Esialgne eelvaade akna avamisel
uuenda_eelvaade(1, esimene["kogus"], esimene["kraad"], esimene["hind"], True)

while True:
    event, values = aken.read()

    if event in (sg.WINDOW_CLOSED, "Sulge"):
        break

    if event in preset_kaart:
        idx, jook = preset_kaart[event]
        margi_aktiivne_kaart(idx)
        aken["-NIMI-"].update(jook["nimi"])
        aken["-KOGUS-"].update(str(jook["kogus"]))
        aken["-KRAAD-"].update(str(jook["kraad"]))
        aken["-HIND-"].update(f"{jook['hind']:.2f}")
        aken["-TK-"].update(1)
        uuenda_eelvaade(1, jook["kogus"], jook["kraad"], jook["hind"], values["-YHIKUHIND-"])

    elif event in ("-KOGUS-", "-KRAAD-", "-HIND-", "-TK-", "-YHIKUHIND-"):
        uuenda_eelvaade(
            values["-TK-"],
            values["-KOGUS-"],
            values["-KRAAD-"],
            values["-HIND-"],
            values["-YHIKUHIND-"],
        )

    elif event == "Lisa nimekirja":
        andmed, viga = parsi_sisendid(
            values["-TK-"],
            values["-KOGUS-"],
            values["-KRAAD-"],
            values["-HIND-"],
            values["-YHIKUHIND-"],
        )
        if viga:
            sg.popup_error(viga, title="Viga")
            continue

        andmed["nimi"] = values["-NIMI-"].strip() or f"Jook {len(joogid_nimekiri) + 1}"
        joogid_nimekiri.append(andmed)
        uuenda_vaade()

    elif event == "Järjesta soodsaima järgi":
        if joogid_nimekiri:
            joogid_nimekiri.sort(key=lambda j: j["hind_ml"])
            uuenda_vaade()

    elif event == "Kustuta valitud":
        valitud = values["-TABEL-"]
        if valitud and 0 <= valitud[0] < len(joogid_nimekiri):
            del joogid_nimekiri[valitud[0]]
            uuenda_vaade()

    elif event == "Tühjenda tabel":
        joogid_nimekiri.clear()
        uuenda_vaade()

aken.close()
