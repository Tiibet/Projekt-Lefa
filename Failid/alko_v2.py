import io
import os
import sys
import subprocess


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


def leia_pildifail(failinimi):
    """Otsib pildifaili skripti kaustast erinevate laienditega."""
    alus, _ = os.path.splitext(failinimi)
    for laiend in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
        kandidaat = os.path.join(SKRIPTI_KAUST, alus + laiend)
        if os.path.exists(kandidaat):
            return kandidaat
    return None


def lae_nupu_pilt(failinimi, laius=64, korgus=96):
    """Loeb pildi olenemata tegelikust formaadist, hoiab proportsioone ja tagastab PNG baidid."""
    failitee = leia_pildifail(failinimi)
    if not failitee:
        return None
    try:
        resample = getattr(Image, "Resampling", Image).LANCZOS
        with Image.open(failitee) as img:
            pilt = img.convert("RGBA")
            pilt.thumbnail((laius - 8, korgus - 6), resample)

            taust = Image.new("RGBA", (laius, korgus), (255, 255, 255, 255))
            x = (laius - pilt.width) // 2
            y = (korgus - pilt.height) // 2
            taust.paste(pilt, (x, y), pilt)

            puhver = io.BytesIO()
            taust.save(puhver, format="PNG")
            return puhver.getvalue()
    except Exception:
        return None


sg.theme("DarkTeal9")

EELMAARATUD_JOOGID = [
    {"nimi": "Viin", "fail": "viin.png", "kogus": 350, "kraad": 40.0, "hind": 6.99},
    {"nimi": "Rumm", "fail": "rumm.png", "kogus": 700, "kraad": 37.5, "hind": 16.99},
    {"nimi": "Vein", "fail": "vein.png", "kogus": 750, "kraad": 12.0, "hind": 6.50},
    {"nimi": "Õlu", "fail": "õlu.png", "kogus": 330, "kraad": 5.0, "hind": 1.49},
    {"nimi": "Longero", "fail": "longero.png", "kogus": 330, "kraad": 5.5, "hind": 1.69},
    {"nimi": "Liköör", "fail": "liköör.png", "kogus": 500, "kraad": 16.0, "hind": 9.99},
    {"nimi": "Viski", "fail": "viski.png", "kogus": 700, "kraad": 40.0, "hind": 22.99},
    {"nimi": "Džinn", "fail": "džinn.png", "kogus": 500, "kraad": 40.0, "hind": 14.99},
    {"nimi": "Siider", "fail": "siider.png", "kogus": 500, "kraad": 4.5, "hind": 1.59},
]

# Loome joogikaardid ja seome nii pildi kui teksti sama joogiga
jookide_kaardid = []
preset_kaart = {}

for idx, jook in enumerate(EELMAARATUD_JOOGID):
    pildi_andmed = lae_nupu_pilt(jook["fail"])
    nupu_voti = f"-PRESET_BTN_{idx}-"
    teksti_voti = f"-PRESET_TXT_{idx}-"
    preset_kaart[nupu_voti] = jook
    preset_kaart[teksti_voti] = jook

    tulp = sg.Column(
        [
            [
                sg.Button(
                    "" if pildi_andmed else jook["nimi"],
                    image_data=pildi_andmed,
                    key=nupu_voti,
                    size=(7, 4) if pildi_andmed is None else (None, None),
                    pad=(2, 2),
                    border_width=0,
                    button_color=("black", "#ffffff"),
                    tooltip=f"{jook['nimi']} ({jook['kogus']} ml, {jook['kraad']}%, {jook['hind']:.2f} €)",
                )
            ],
            [
                sg.Text(
                    jook["nimi"],
                    key=teksti_voti,
                    enable_events=True,
                    font=("Helvetica", 9, "bold"),
                    text_color="black",
                    background_color="#ffffff",
                    justification="center",
                    expand_x=True,
                    pad=(2, (0, 4)),
                )
            ],
        ],
        element_justification="center",
        pad=(5, 5),
        background_color="#ffffff",
    )
    jookide_kaardid.append(tulp)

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

joogid_nimekiri = []

layout = [
    [sg.Text("Alkoholi hinna ja kanguse võrdleja", font=("Helvetica", 15, "bold"))],
    [
        sg.Frame(
            "Vali jook (klõpsa eeltäitmiseks)",
            [
                [sg.Column([jookide_kaardid[:5]], background_color="#e0e0e0", element_justification="center")],
                [sg.Column([jookide_kaardid[5:]], background_color="#e0e0e0", element_justification="center")],
            ],
            background_color="#e0e0e0",
            element_justification="center",
            expand_x=True,
        )
    ],
    [
        sg.Frame(
            "Sisesta või muuda andmeid",
            [
                [
                    sg.Text("Nimetus:", size=(11, 1)),
                    sg.Input(key="-NIMI-", size=(18, 1), default_text="Viin"),
                    sg.Text("Kogus (tk):", size=(9, 1)),
                    sg.Spin(
                        values=list(range(1, 101)),
                        initial_value=1,
                        key="-TK-",
                        size=(5, 1),
                        enable_events=True,
                    ),
                    sg.Checkbox(
                        "Hind on ühe tk kohta",
                        default=True,
                        key="-YHIKUHIND-",
                        enable_events=True,
                    ),
                ],
                [
                    sg.Text("Pudeli maht (ml):", size=(13, 1)),
                    sg.Input(key="-KOGUS-", size=(8, 1), default_text="350", enable_events=True),
                    sg.Text("Kraad (%):", size=(8, 1)),
                    sg.Input(key="-KRAAD-", size=(7, 1), default_text="40.0", enable_events=True),
                    sg.Text("Hind (€):", size=(7, 1)),
                    sg.Input(key="-HIND-", size=(8, 1), default_text="6.99", enable_events=True),
                    sg.Button(
                        "Lisa nimekirja",
                        bind_return_key=True,
                        button_color=("white", "#2e7d32"),
                        pad=((10, 0), 0),
                    ),
                ],
                [
                    sg.Text(
                        "",
                        key="-EELVAADE-",
                        font=("Helvetica", 9, "italic"),
                        text_color="#b2dfdb",
                        pad=(5, (6, 2)),
                    )
                ],
            ],
            expand_x=True,
        )
    ],
    [
        sg.Table(
            values=[],
            headings=veerud,
            max_col_width=25,
            auto_size_columns=True,
            justification="right",
            num_rows=8,
            key="-TABEL-",
            select_mode=sg.TABLE_SELECT_MODE_BROWSE,
            enable_events=True,
            expand_x=True,
            expand_y=True,
        )
    ],
    [
        sg.Text("", key="-SOODSAIM-", font=("Helvetica", 11, "bold"), text_color="#ffd54f"),
    ],
    [
        sg.Button("Järjesta soodsaima järgi"),
        sg.Push(),
        sg.Button("Kustuta valitud", button_color=("white", "#c62828")),
        sg.Button("Tühjenda tabel"),
        sg.Button("Sulge"),
    ],
]

aken = sg.Window("Alko Kalkulaator", layout, finalize=True, resizable=True)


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
        aken["-SOODSAIM-"].update("")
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
            rea_varvid.append((idx, "black", "#ffd54f"))
            parimad_nimed.append(j["nimi"])

    aken["-TABEL-"].update(values=tabeli_read, row_colors=rea_varvid)

    nimed_tekst = ", ".join(dict.fromkeys(parimad_nimed))
    aken["-SOODSAIM-"].update(
        f"🏆 Soodsaim valik: {nimed_tekst} "
        f"({min_hind:.4f} € / 1 ml  |  {min_hind * 100:.2f} € / 100 ml puhast alkoholi)"
    )


# Esialgne eelvaade akna avamisel
uuenda_eelvaade(1, 350, 40.0, 6.99, True)

while True:
    event, values = aken.read()

    if event in (sg.WINDOW_CLOSED, "Sulge"):
        break

    if event in preset_kaart:
        jook = preset_kaart[event]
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