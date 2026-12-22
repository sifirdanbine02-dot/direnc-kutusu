import json, datetime as dt
from zoneinfo import ZoneInfo
import yfinance as yf

SOL, SAG, EN_FAZLA = 5, 5, 10   # indikatördeki ayarlarla aynı
YAKIN = 3.0                    # "Dirence yakın" sınırı (%)

def tara(kod, df, simdi):
    g = [d.date() for d in df.index]
    o, h, c = df["Open"].tolist(), df["High"].tolist(), df["Close"].tolist()
    kutular, sonuc = [], []

    def kayit(tur, k, i):
        onaysiz = g[i] == simdi.date() and simdi.time() < dt.time(18, 15)
        return {"kod": kod, "tur": tur, "tepe": str(g[k["p"]]), "alt": round(k["alt"], 2),
                "ust": round(k["ust"], 2), "fiyat": round(c[i], 2), "tarih": str(g[i]),
                "onaysiz": onaysiz}

    for i in range(len(c)):
        for k in kutular[:]:
            if c[i] > k["ust"]:
                if (g[-1] - g[i]).days <= 60:
                    sonuc.append(kayit("kirilim", k, i))
                kutular.remove(k)
        p = i - SAG
        if p < SOL:
            continue
        if h[p] >= max(h[p-SOL:p]) and h[p] > max(h[p+1:i+1]):
            ust, alt = h[p], max(o[p], c[p])
            if not any(alt <= k["ust"] and ust >= k["alt"] for k in kutular):
                kutular.append({"p": p, "ust": ust, "alt": alt})
                kutular = kutular[-EN_FAZLA:]

    son = len(c) - 1
    for k in kutular:
        if c[son] >= k["alt"]:
            sonuc.append(kayit("kutuda", k, son))
        elif (k["alt"] - c[son]) / c[son] * 100 <= YAKIN:
            sonuc.append(kayit("yakin", k, son))
    return sonuc

if __name__ == "__main__":
    simdi = dt.datetime.now(ZoneInfo("Europe/Istanbul"))
    kodlar = open("hisseler.txt").read().split()
    liste, okunan = [], 0
    for kod in kodlar:
        try:
            df = yf.Ticker(kod + ".IS").history(period="1y", auto_adjust=True)
            df = df.dropna(subset=["Open", "High", "Close"])
            if len(df) > SOL + SAG:
                liste += tara(kod, df, simdi)
                okunan += 1
        except Exception as e:
            print(kod, "okunamadı:", e)
    if okunan == 0:
        raise SystemExit("Hiç veri alınamadı")
    json.dump({"guncelleme": simdi.strftime("%d.%m.%Y %H:%M"), "bugun": str(simdi.date()),
               "okunan": okunan, "toplam": len(kodlar), "liste": liste},
              open("data.json", "w"), ensure_ascii=False)
    print(okunan, "hisse,", len(liste), "uyarı")
