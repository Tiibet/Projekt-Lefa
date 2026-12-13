import os
import sys 
import io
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
from PIL import Image, ImageOps

# 2. Skripti ja piltide kausta tuvastamine
SKRIPTI_KAUST = os.path.dirname(os.path.abspath(__file__))
PILTIDE_KAUST = os.path.join(SKRIPTI_KAUST, "Pildid")
LANCZOS = getattr(Image, "Resampling", Image).LANCZOS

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


def leia_pildi_teekond(failinimi):
    """Otsib pilti esmalt Pildid alamkaustast ja vajadusel kõrvalkaustadest."""
    voimalikud_teed = [
        os.path.join(PILTIDE_KAUST, failinimi),
        os.path.join(SKRIPTI_KAUST, failinimi),
        os.path.join(SKRIPTI_KAUST, "alko_kalkulaator_valmis", failinimi),
    ]
    for tee in voimalikud_teed:
        if os.path.exists(tee):
            return tee
    return None


def valmista_joogi_pilt(pildi_teekond, laius=105, korgus=120):
    """Muudab pildi suuremaks, teravaks ja asetab puhtale valgele taustale."""
    taust = Image.new("RGBA", (laius, korgus), (255, 255, 255, 255))

    if pildi_teekond and os.path.exists(pildi_teekond):
        with Image.open(pildi_teekond) as algne:
            pilt = algne.convert("RGBA")
            pilt = ImageOps.contain(pilt, (laius - 16, korgus - 14), method=LANCZOS)
            x = (laius - pilt.width) // 2
            y = (korgus - pilt.height) // 2
            taust.paste(pilt, (x, y), pilt)

    puhver = io.BytesIO()
    taust.save(puhver, format="PNG")
    return puhver.getvalue()


# Loome iga joogi jaoks puhta valge kaardi: suurem pilt üleval, nimi ja info all
jookide_kaardid = []
for jook in EELMAARATUD_JOOGID:
    pildi_teekond = leia_pildi_teekond(jook["fail"])
    pildi_andmed = valmista_joogi_pilt(pildi_teekond, laius=105, korgus=120)
    kaardi_voti = f"-PRESET_{jook['nimi']}-"

    kaart = sg.Column([
        [
            sg.Button(
                "",
                image_data=pildi_andmed,
                key=kaardi_voti,
                border_width=0,
                pad=(4, (6, 2)),
                button_color=("#000000", "#ffffff"),
                mouseover_colors=("#000000", "#eef4f8"),
            )
        ],
        [
            sg.Text(
                jook["nimi"],
                font=("Helvetica", 10, "bold"),
                text_color="#111111",
                background_color="#ffffff",
                justification="center",
                expand_x=True,
                enable_events=True,
                key=f"-LABEL_{jook['nimi']}-",
                pad=(4, 0),
            )
        ],
        [
            sg.Text(
                f"{jook['kogus']} ml • {jook['kraad']}%",
                font=("Helvetica", 8),
                text_color="#555555",
                background_color="#ffffff",
                justification="center",
                expand_x=True,
                enable_events=True,
                key=f"-INFO_{jook['nimi']}-",
                pad=(4, (0, 6)),
            )
        ]
    ], element_justification="center", pad=(6, 6), background_color="#ffffff")

    jookide_kaardid.append(kaart)

veerud = [
    "#", "Nimetus", "Tk", "Ühe maht (ml)", "Kokku (ml)",
    "Kraad (%)", "Hind (€)", "Puhas alko (ml)", "1 ml hind (€)"
]
joogid_andmed = []

# Vasak paneel: suured joogikaardid (5 ülemises, 4 alumises reas)
vasak_paneel = sg.Frame(
    "1. Vali jook kiirvalikust",
    [
        jookide_kaardid[:5],
        jookide_kaardid[5:],
    ],
    font=("Helvetica", 11, "bold"),
    pad=((0, 12), 0),
    background_color="#12323d",
)

# Parem paneel: andmete sisestus + soodsaima joogi esiletõst
parem_paneel = sg.Column([
    [
        sg.Frame(
            "2. Sisesta või muuda andmeid",
            [
                [
                    sg.Text("Nimetus:", size=(14, 1), font=("Helvetica", 10)),
                    sg.Input(key="-NIMI-", size=(20, 1), default_text="Viin", font=("Helvetica", 10)),
                ],
                [
                    sg.Text("Kogus (tk):", size=(14, 1), font=("Helvetica", 10)),
                    sg.Spin(
                        values=list(range(1, 101)),
                        initial_value=1,
                        key="-TK-",
                        size=(8, 1),
                        font=("Helvetica", 10),
                    ),
                ],
                [
                    sg.Text("Pudeli maht (ml):", size=(14, 1), font=("Helvetica", 10)),
                    sg.Input(key="-KOGUS-", size=(10, 1), default_text="350", font=("Helvetica", 10)),
                ],
                [
                    sg.Text("Kangus (%):", size=(14, 1), font=("Helvetica", 10)),
                    sg.Input(key="-KRAAD-", size=(10, 1), default_text="40.0", font=("Helvetica", 10)),
                ],
                [
                    sg.Text("Koguhind (€):", size=(14, 1), font=("Helvetica", 10)),
                    sg.Input(key="-HIND-", size=(10, 1), default_text="6.99", font=("Helvetica", 10)),
                ],
                [
                    sg.Button(
                        "➕ Lisa võrdlusesse",
                        key="Lisa nimekirja",
                        bind_return_key=True,
                        button_color=("white", "#2e7d32"),
                        font=("Helvetica", 10, "bold"),
                        expand_x=True,
                        pad=(4, (10, 4)),
                    )
                ],
            ],
            font=("Helvetica", 11, "bold"),
            expand_x=True,
        )
    ],
    [
        sg.Frame(
            "Parim hinna ja kanguse suhe",
            [
                [
                    sg.Text(
                        "Lisa vähemalt üks jook võrdlusesse...",
                        key="-SOODSAIM-",
                        font=("Helvetica", 10, "bold"),
                        text_color="#ffd54f",
                        size=(34, 3),
                    )
                ]
            ],
            font=("Helvetica", 11, "bold"),
            expand_x=True,
            pad=(0, (10, 0)),
        )
    ]
], vertical_alignment="top", expand_x=True)

layout = [
    [
        sg.Text(
            "Alkoholi hinna ja kanguse võrdleja",
            font=("Helvetica", 16, "bold"),
            pad=(0, (0, 8)),
        )
    ],
    [vasak_paneel, parem_paneel],
    [
        sg.Frame(
            "3. Võrdlustabel",
            [
                [
                    sg.Table(
                        values=joogid_andmed,
                        headings=veerud,
                        col_widths=[4, 16, 5, 13, 12, 10, 10, 15, 15],
                        auto_size_columns=False,
                        justification="right",
                        num_rows=8,
                        row_height=28,
                        alternating_row_color="#163b45",
                        selected_row_colors=("white", "#2e7d32"),
                        key="-TABEL-",
                        enable_events=True,
                        expand_x=True,
                        expand_y=True,
                    )
                ],
                [
                    sg.Push(),
                    sg.Button("Kustuta valitud", button_color=("white", "#c62828"), font=("Helvetica", 10)),
                    sg.Button("Tühjenda tabel", font=("Helvetica", 10)),
                    sg.Button("Sulge", font=("Helvetica", 10)),
                ]
            ],
            font=("Helvetica", 11, "bold"),
            expand_x=True,
            expand_y=True,
            pad=(0, (10, 0)),
        )
    ],
]

aken = sg.Window("Alko Kalkulaator", layout, resizable=True, finalize=True)


def uuenda_tulemused():
    if not joogid_andmed:
        aken["-SOODSAIM-"].update("Lisa vähemalt üks jook võrdlusesse...")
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
        f"🏆 Soodsaim valik: {soodsaim[1]}\n"
        f"{soodsaim[8]:.4f} € / 1 ml puhast alkoholi"
    )


while True:
    event, values = aken.read()

    if event in (sg.WINDOW_CLOSED, "Sulge"):
        break

    if isinstance(event, str) and (
        event.startswith("-PRESET_") or event.startswith("-LABEL_") or event.startswith("-INFO_")
    ):
        valitud = event.split("_", 1)[1][:-1]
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
                round(hind_ml, 4),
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
        uuenda_tulemused()

aken.close()
