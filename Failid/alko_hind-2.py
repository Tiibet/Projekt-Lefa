import os
import sys
import subprocess

# 1. Automaatne teekide paigaldus (FreeSimpleGUI ja Pillow piltide jaoks)
def paigalda_kui_puudu(moodul, paketi_nimi=None):
    if paketi_nimi is None:
        paketi_nimi = moodul
    try:
        __import__(moodul)
    except ModuleNotFoundError:
        print(f"Paigaldan vajaliku teegi ({paketi_nimi})...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", paketi_nimi])

paigalda_kui_puudu("FreeSimpleGUI")
paigalda_kui_puudu("PIL", "Pillow")

import FreeSimpleGUI as sg

# 2. Skripti kausta tuvastamine (tagab piltide leidmise ükskõik kust käivitades)
SKRIPTI_KAUST = os.path.dirname(os.path.abspath(__file__))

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

# Loome iga joogi jaoks tulba: pilt üleval, nimi mustalt all
jookide_kaardid = []
for jook in EELMAARATUD_JOOGID:
    # Otsime pilti alati skripti asukohakaustast
    pildi_teekond = os.path.join(SKRIPTI_KAUST, jook["fail"])
    on_pilt = os.path.exists(pildi_teekond)
    
    tulp = sg.Column([
        [
            sg.Button(
                "",
                image_filename=pildi_teekond if on_pilt else None,
                key=f"-PRESET_{jook['nimi']}-",
                size=(6, 4) if not on_pilt else (None, None),
                pad=(0, 0),
                button_color=("#ffffff", "#f0f0f0")
            )
        ],
        [
            sg.Text(
                jook["nimi"],
                font=("Helvetica", 9, "bold"),
                text_color="black",
                background_color="#ffffff",
                justification="center",
                expand_x=True,
                pad=(0, (2, 0))
            )
        ]
    ], element_justification="center", pad=(4, 4), background_color="#ffffff")
    
    jookide_kaardid.append(tulp)

veerud = ["#", "Nimetus", "Tk", "Ühe maht (ml)", "Kokku (ml)", "Kraad (%)", "Hind (€)", "Puhas alko (ml)", "1 ml hind (€)"]
joogid_andmed = []

layout = [
    [sg.Text("Alkoholi hinna ja kanguse võrdleja", font=("Helvetica", 14, "bold"))],
    [
        sg.Frame("Vali jook", [
            jookide_kaardid[:5],  # Esimene rida
            jookide_kaardid[5:]   # Teine rida
        ], background_color="#e0e0e0")
    ],
    [
        sg.Frame("Sisesta või muuda andmeid", [
            [
                sg.Text("Nimetus:", size=(10, 1)), 
                sg.Input(key="-NIMI-", size=(18, 1), default_text="Viin"),
                sg.Text("Kogus (tk):", size=(9, 1)),
                sg.Spin(values=list(range(1, 101)), initial_value=1, key="-TK-", size=(5, 1))
            ],
            [
                sg.Text("Pudeli maht (ml):", size=(12, 1)), 
                sg.Input(key="-KOGUS-", size=(8, 1), default_text="350"),
                sg.Text("Kraad (%):", size=(8, 1)), 
                sg.Input(key="-KRAAD-", size=(6, 1), default_text="40.0"),
                sg.Text("Koguhind (€):", size=(10, 1)), 
                sg.Input(key="-HIND-", size=(8, 1), default_text="6.99"),
                sg.Button("Lisa nimekirja", bind_return_key=True, button_color=("white", "#2e7d32"))
            ]
        ])
    ],
    [
        sg.Table(
            values=joogid_andmed,
            headings=veerud,
            max_col_width=25,
            auto_size_columns=True,
            justification="right",
            num_rows=7,
            key="-TABEL-",
            enable_events=True,
            expand_x=True
        )
    ],
    [
        sg.Text("", key="-SOODSAIM-", font=("Helvetica", 11, "bold"), text_color="#ffd54f"),
        sg.Push(),
        sg.Button("Kustuta valitud", button_color=("white", "#c62828")),
        sg.Button("Tühjenda tabel"),
        sg.Button("Sulge")
    ]
]

aken = sg.Window("Alko Kalkulaator", layout, finalize=True)

def uuenda_tulemused():
    if not joogid_andmed:
        aken["-SOODSAIM-"].update("")
        return

    min_hind = float("inf")
    parim_indeks = -1

    for idx, rida in enumerate(joogid_andmed):
        ml_hind = rida[8]
        if ml_hind < min_hind:
            min_hind = ml_hind
            parim_indeks = idx

    soodsaim = joogid_andmed[parim_indeks]
    aken["-SOODSAIM-"].update(
        f"🏆 Soodsaim valik: {soodsaim[1]} ({soodsaim[8]:.4f} € / 1 ml puhast alkoholi)"
    )

while True:
    event, values = aken.read()

    if event in (sg.WINDOW_CLOSED, "Sulge"):
        break

    if event.startswith("-PRESET_"):
        valitud = event.replace("-PRESET_", "").replace("-", "")
        for jook in EELMAARATUD_JOOGID:
            if jook["nimi"] == valitud:
                aken["-NIMI-"].update(jook["nimi"])
                aken["-KOGUS-"].update(str(jook["kogus"]))
                aken["-KRAAD-"].update(str(jook["kraad"]))
                aken["-HIND-"].update(f"{jook['hind']:.2f}")
                aken["-TK-"].update(1)
                break

    if event == "Lisa nimekirja":
        try:
            nimi = values["-NIMI-"].strip() or f"Jook {len(joogid_andmed) + 1}"
            tk = int(values["-TK-"])
            yksik_ml = float(values["-KOGUS-"].replace(",", "."))
            kraad = float(values["-KRAAD-"].replace(",", "."))
            hind = float(values["-HIND-"].replace(",", "."))

            if yksik_ml <= 0 or kraad <= 0 or hind < 0 or tk <= 0:
                sg.popup_error("Arvud peavad olema positiivsed!")
                continue

            kogu_ml = yksik_ml * tk
            puhas_alko = kogu_ml * kraad / 100.0
            hind_ml = hind / puhas_alko

            uus_rida = [
                len(joogid_andmed) + 1,
                nimi,
                tk,
                f"{yksik_ml:.0f}",
                f"{kogu_ml:.0f}",
                f"{kraad:.1f}",
                f"{hind:.2f}",
                round(puhas_alko, 2),
                round(hind_ml, 4)
            ]
            joogid_andmed.append(uus_rida)
            aken["-TABEL-"].update(values=joogid_andmed)
            uuenda_tulemused()

        except ValueError:
            sg.popup_error("Palun sisesta korrektsed numbrid!")

    if event == "Kustuta valitud":
        valitud = values["-TABEL-"]
        if valitud:
            del joogid_andmed[valitud[0]]
            for idx, rida in enumerate(joogid_andmed):
                rida[0] = idx + 1
            aken["-TABEL-"].update(values=joogid_andmed)
            uuenda_tulemused()

    if event == "Tühjenda tabel":
        joogid_andmed.clear()
        aken["-TABEL-"].update(values=joogid_andmed)
        aken["-SOODSAIM-"].update("")

aken.close()
