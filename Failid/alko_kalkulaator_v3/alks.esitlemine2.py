import io
import os
import sys
import subprocess


# 1. Vajalike teekide automaatne paigaldus
def paigalda_kui_puudu(moodul, paketi_nimi=None):
    if paketi_nimi is None:
        paketi_nimi = moodul
    try:
        __import__(moodul)
    except ModuleNotFoundError:
        print(f"Paigaldan teegi: {paketi_nimi}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", paketi_nimi])


if not getattr(sys, "frozen", False):
    paigalda_kui_puudu("FreeSimpleGUI")
    paigalda_kui_puudu("PIL", "Pillow")

from PIL import Image
import FreeSimpleGUI as sg

# 2. Skripti kausta asukoht ja piltide mõõdud
if getattr(sys, "frozen", False):
    SKRIPTI_KAUST = sys._MEIPASS
else:
    SKRIPTI_KAUST = os.path.dirname(os.path.abspath(__file__))

PILT_LAIUS = 76
PILT_KORGUS = 104


def leia_pildifail(failinimi):
    """Otsib pildifaili skripti kaustast."""
    alus = os.path.splitext(failinimi)[0].lower()
    lubatud = [".png", ".jpg", ".jpeg", ".webp", ".gif"]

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
    """Muudab pildi sobivasse mõõtu ja asetab valgele kaardile."""
    failitee = leia_pildifail(failinimi)
    if not failitee:
        return None

    try:
        pilt = Image.open(failitee).convert("RGBA")
        pilt.thumbnail((laius - 2 * marginaal, korgus - 2 * marginaal))

        taust = Image.new("RGBA", (laius, korgus), (255, 255, 255, 255))
        x = (laius - pilt.width) // 2
        y = (korgus - pilt.height) // 2
        taust.paste(pilt, (x, y), pilt)

        puhver = io.BytesIO()
        taust.save(puhver, format="PNG")
        return puhver.getvalue()
    except Exception:
        return None


# 3. Värvipalett ja teema
TAUST_BG = "#ff59db"
PANEEL_BG = "#7D0977"
TABEL_PAIS = "#50057f"
TABEL_RIDA_2 = "#ED17BB"
AKTSENT_KULD = "#e1bf4c"
SILDI_TAUST = "#ffffff"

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

# 4. Eelmääratud joogid ja joogikaartide loomine
EELMAARATUD_JOOGID = [
    {"nimi": "Viin", "kogus": 500, "kraad": 40.0, "hind": 7.79},
    {"nimi": "Rumm", "kogus": 700, "kraad": 37.5, "hind": 22.99},
    {"nimi": "Vein", "kogus": 750, "kraad": 11.5, "hind": 6.50},
    {"nimi": "Õlu", "kogus": 330, "kraad": 4.7, "hind": 1.29},
    {"nimi": "Longero", "kogus": 330, "kraad": 5.5, "hind": 1.59},
    {"nimi": "Liköör", "kogus": 500, "kraad": 16.0, "hind": 9.99},
    {"nimi": "Viski", "kogus": 500, "kraad": 40.0, "hind": 21.69},
    {"nimi": "Džinn", "kogus": 500, "kraad": 40.0, "hind": 14.99},
    {"nimi": "Siider", "kogus": 500, "kraad": 4.5, "hind": 1.69},
]

jookide_kaardid = []
preset_kaart = {}
sildi_votmed = []

for idx, jook in enumerate(EELMAARATUD_JOOGID):
    failinimi = f"{jook['nimi'].lower()}.png"
    pildi_andmed = lae_nupu_pilt(failinimi)

    nupu_voti = f"-PRESET_BTN_{idx}-"
    teksti_voti = f"-PRESET_TXT_{idx}-"
    preset_kaart[nupu_voti] = (idx, jook)
    preset_kaart[teksti_voti] = (idx, jook)
    sildi_votmed.append(teksti_voti)

    sildi_varv = AKTSENT_KULD if idx == 0 else SILDI_TAUST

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
                    background_color=sildi_varv,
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

# 5. Kasutajaliidese paigutus (layout)
veerud = ["#", "Nimetus", "Tk", "Ühe maht (ml)", "Kokku (ml)", "Kraad (%)", "Koguhind (€)", "Puhas alko (ml)", "1 ml hind (€)"]
veeru_laiused = [4, 15, 5, 14, 12, 10, 13, 15, 14]

joogid_nimekiri = []
aktiivne_idx = 0
esimene = EELMAARATUD_JOOGID[0]

layout = [
    [sg.Text("Alkoholi hinna ja kanguse võrdleja", font=("Segoe UI", 16, "bold"), text_color="#ffffff", pad=((4, 0), (4, 8)))],
    [
        sg.Frame(
            "Vali jook (klõpsa eeltäitmiseks)",
            [[sg.Column([jookide_kaardid], background_color=PANEEL_BG, element_justification="center", pad=(4, 4))]],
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
                    sg.Input(key="-NIMI-", size=(20, 1), default_text=esimene["nimi"]),
                    sg.Text("Kogus (tk):", size=(10, 1), background_color=PANEEL_BG, pad=((16, 4), 4)),
                    sg.Spin(list(range(1, 101)), initial_value=1, key="-TK-", size=(5, 1), enable_events=True),
                    sg.Checkbox("Hind on ühe tk kohta", default=True, key="-YHIKUHIND-", enable_events=True, background_color=PANEEL_BG, pad=((16, 4), 4)),
                ],
                [
                    sg.Text("Pudeli maht (ml):", size=(13, 1), background_color=PANEEL_BG),
                    sg.Input(key="-KOGUS-", size=(9, 1), default_text=str(esimene["kogus"]), enable_events=True),
                    sg.Text("Kraad (%):", size=(9, 1), background_color=PANEEL_BG, pad=((16, 4), 4)),
                    sg.Input(key="-KRAAD-", size=(7, 1), default_text=str(esimene["kraad"]), enable_events=True),
                    sg.Text("Hind (€):", size=(8, 1), background_color=PANEEL_BG, pad=((16, 4), 4)),
                    sg.Input(key="-HIND-", size=(8, 1), default_text=f"{esimene['hind']:.2f}", enable_events=True),
                    sg.Push(background_color=PANEEL_BG),
                    sg.Button("Lisa nimekirja", bind_return_key=True, button_color=("white", "#2e7d32"), font=("Segoe UI", 10, "bold"), size=(14, 1), pad=((12, 6), 4)),
                ],
                [sg.Text("", key="-EELVAADE-", font=("Segoe UI", 9, "italic"), text_color="#b2dfdb", background_color=PANEEL_BG, pad=(6, (6, 4)))],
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
            background_color=PANEEL_BG,
            alternating_row_color=TABEL_RIDA_2,
            text_color="#ffffff",
            selected_row_colors=("#102027", "#80cbc4"),
            expand_x=True,
            expand_y=True,
            pad=(4, (0, 6)),
        )
    ],
    [sg.Text("Lisa jooke tabelisse, et näha soodsaimat valikut.", key="-SOODSAIM-", font=("Segoe UI", 11, "bold"), text_color=AKTSENT_KULD, pad=(6, (2, 6)))],
    [
        sg.Button("Järjesta soodsaima järgi", font=("Segoe UI", 9, "bold"), pad=(4, 4)),
        sg.Push(),
        sg.Button("Kustuta valitud", button_color=("white", "#c62828"), font=("Segoe UI", 9, "bold"), pad=(4, 4)),
        sg.Button("Tühjenda tabel", font=("Segoe UI", 9), pad=(4, 4)),
        sg.Button("Sulge", font=("Segoe UI", 9), pad=(4, 4)),
    ],
]

aken = sg.Window("Alko Kalkulaator", layout, font=("Segoe UI", 10), finalize=True, resizable=True, margins=(12, 10))


# 6. Arvutused ja vaate uuendamise funktsioonid
def margi_aktiivne_kaart(uus_idx):
    """Tõstab valitud joogikaardi sildi kuldselt esile."""
    global aktiivne_idx
    aken[sildi_votmed[aktiivne_idx]].update(background_color=SILDI_TAUST)
    aken[sildi_votmed[uus_idx]].update(background_color=AKTSENT_KULD)
    aktiivne_idx = uus_idx


def parsi_sisendid(tk_val, kogus_val, kraad_val, hind_val, on_yhikuhind):
    """Kontrollib sisestatud numbreid ja arvutab alkoholi koguse ning hinna."""
    try:
        tk = int(str(tk_val).strip())
        yksik_ml = float(str(kogus_val).strip().replace(",", "."))
        kraad = float(str(kraad_val).strip().replace(",", "."))
        hind = float(str(hind_val).strip().replace(",", "."))
    except ValueError:
        return None, "Palun sisesta korrektsed numbrid!"

    if tk <= 0 or yksik_ml <= 0:
        return None, "Kogus (tk) ja pudeli maht peavad olema suuremad kui 0!"
    if kraad <= 0 or kraad > 100:
        return None, "Kraad peab olema vahemikus 0 kuni 100%!"
    if hind < 0:
        return None, "Hind ei saa olla negatiivne!"

    kogu_ml = yksik_ml * tk
    koguhind = hind * tk if on_yhikuhind else hind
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
    """Uuendab reaalajas arvutuste eelvaadet sisestuskastide all."""
    andmed, viga = parsi_sisendid(tk_val, kogus_val, kraad_val, hind_val, on_yhikuhind)
    if viga:
        aken["-EELVAADE-"].update("Eelvaade: sisesta korrektsed andmed")
    else:
        aken["-EELVAADE-"].update(
            f"Eelvaade: {andmed['tk']} × {andmed['yksik_ml']:.0f} ml = {andmed['kogu_ml']:.0f} ml  |  "
            f"Koguhind: {andmed['koguhind']:.2f} €  |  Puhas alko: {andmed['puhas_alko']:.2f} ml  |  "
            f"1 ml hind: {andmed['hind_ml']:.4f} €"
        )


def uuenda_vaade():
    """Uuendab tabeli read, värvib soodsaima rea kuldseks ja kuvab võitja."""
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
            if j["nimi"] not in parimad_nimed:
                parimad_nimed.append(j["nimi"])

    aken["-TABEL-"].update(values=tabeli_read, row_colors=rea_varvid)
    nimed_tekst = ", ".join(parimad_nimed)
    aken["-SOODSAIM-"].update(
        f"🏆 Soodsaim valik: {nimed_tekst} ({min_hind:.4f} € / 1 ml  |  {min_hind * 100:.2f} € / 100 ml puhast alkoholi)"
    )


def hinna_jargi(jook):
    """Abifunktsioon tabeli sorteerimiseks 1 ml hinna alusel."""
    return jook["hind_ml"]


# 7. Sündmuste tsükkel (programmi põhitöö)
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
        uuenda_eelvaade(values["-TK-"], values["-KOGUS-"], values["-KRAAD-"], values["-HIND-"], values["-YHIKUHIND-"])

    elif event == "Lisa nimekirja":
        andmed, viga = parsi_sisendid(values["-TK-"], values["-KOGUS-"], values["-KRAAD-"], values["-HIND-"], values["-YHIKUHIND-"])
        if viga:
            sg.popup_error(viga, title="Viga")
            continue

        nimi = values["-NIMI-"].strip()
        if not nimi:
            nimi = f"Jook {len(joogid_nimekiri) + 1}"
        andmed["nimi"] = nimi

        joogid_nimekiri.append(andmed)
        uuenda_vaade()

    elif event == "Järjesta soodsaima järgi":
        if joogid_nimekiri:
            joogid_nimekiri.sort(key=hinna_jargi)
            uuenda_vaade()

    elif event == "Kustuta valitud":
        valitud = values["-TABEL-"]
        if valitud:
            del joogid_nimekiri[valitud[0]]
            uuenda_vaade()

    elif event == "Tühjenda tabel":
        joogid_nimekiri.clear()
        uuenda_vaade()

aken.close()
