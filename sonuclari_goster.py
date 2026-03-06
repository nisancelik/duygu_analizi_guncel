# -*- coding: utf-8 -*-
"""
Analiz sonuclarini tarayicida renkli tablo ile gosterir.
Calistir: python sonuclari_goster.py
Sonra: analizler/duygu_sonuclari.html dosyasini tarayicida ac.
"""
import os
import pandas as pd

CSV_DOSYA = os.path.join("analizler", "AAPL_hisse_bazli_analiz.csv")
HTML_DOSYA = os.path.join("analizler", "duygu_sonuclari.html")


def main():
    if not os.path.isfile(CSV_DOSYA):
        print(f"Hata: {CSV_DOSYA} bulunamadi. Once aapl_analiz.py ve hisse_bazli_analiz.py calistir.")
        return

    df = pd.read_csv(CSV_DOSYA)
    if df.empty:
        print("Uyari: Dosya bos.")
        return

    # Sinifa gore renk
    def renk(sinif):
        s = str(sinif).lower()
        if "pozitif" in s:
            return "#22c55e"
        if "negatif" in s:
            return "#ef4444"
        if "nötr" in s or "notr" in s:
            return "#64748b"
        return "#94a3b8"  # belirsiz

    def badge(sinif):
        s = str(sinif).lower()
        if "pozitif" in s:
            return '<span style="background:#22c55e;color:white;padding:4px 12px;border-radius:6px;font-weight:bold;">POZITIF</span>'
        if "negatif" in s:
            return '<span style="background:#ef4444;color:white;padding:4px 12px;border-radius:6px;font-weight:bold;">NEGATIF</span>'
        if "nötr" in s or "notr" in s:
            return '<span style="background:#64748b;color:white;padding:4px 12px;border-radius:6px;font-weight:bold;">NOTR</span>'
        return '<span style="background:#94a3b8;color:white;padding:4px 12px;border-radius:6px;">BELIRSIZ</span>'

    rows = []
    for _, r in df.iterrows():
        cumle_kisa = (str(r.get("cumle", ""))[:120] + "...") if len(str(r.get("cumle", ""))) > 120 else str(r.get("cumle", ""))
        cumle_kisa = cumle_kisa.replace("<", "&lt;").replace(">", "&gt;")
        rows.append(f"""
        <tr style="border-bottom:1px solid #e2e8f0;">
            <td style="padding:10px;">{r.get('ticker', '')}</td>
            <td style="padding:10px;max-width:300px;">{cumle_kisa}</td>
            <td style="padding:10px;">{badge(r.get('sinif', ''))}</td>
            <td style="padding:10px;">%{r.get('guven', 0)}</td>
        </tr>""")

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Duygu Analizi Sonuclari</title>
    <style>
        body {{ font-family: 'Segoe UI', sans-serif; margin: 24px; background: #f8fafc; }}
        h1 {{ color: #1e293b; }}
        table {{ border-collapse: collapse; background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden; }}
        th {{ background: #1e293b; color: white; padding: 12px; text-align: left; }}
        td {{ padding: 10px; }}
        tr:hover {{ background: #f1f5f9; }}
    </style>
</head>
<body>
    <h1>Duygu Analizi Sonuclari</h1>
    <p><b>POZITIF</b> = Olumlu | <b>NEGATIF</b> = Olumsuz | <b>NOTR</b> = Nötr | <b>BELIRSIZ</b> = Belirlenemedi</p>
    <table>
        <thead>
            <tr>
                <th>HISSE</th>
                <th>CUMLE</th>
                <th>DUYGU</th>
                <th>GUVEN</th>
            </tr>
        </thead>
        <tbody>
            {chr(10).join(rows)}
        </tbody>
    </table>
</body>
</html>"""

    os.makedirs(os.path.dirname(HTML_DOSYA), exist_ok=True)
    with open(HTML_DOSYA, "w", encoding="utf-8") as f:
        f.write(html)

    abs_path = os.path.abspath(HTML_DOSYA)
    print("=" * 50)
    print("Tamamlandi! Tarayicida ac:")
    print(f"  {abs_path}")
    print("=" * 50)
    try:
        import webbrowser
        webbrowser.open(f"file:///{abs_path.replace(os.sep, '/')}")
    except Exception:
        pass


if __name__ == "__main__":
    main()
