# Bezahlte Werbung nachgemessen (2.1.2027) — nur lesend, nichts geändert

Anlass: `social` liefert in 90 Tagen **41 798 Schweizer Sitzungen, einen einzigen Warenkorb
und null Käufe** (→ `dropship/seitenpruefung-0201/README.md`). Die Frage war, wie viel davon
bezahlt ist, was die Kampagne gebracht hat, und ob Käufe daraus bei Shopify unter einem
anderen Kanal landen.

**An der Kampagne und am Budget ist nichts geändert worden.**

## 1. Fast alles unter «social» ist gar kein Besucher
Von den Social-Sitzungen tragen nur rund 600 überhaupt eine Markierung. Die übrigen
**64 691** (weltweit, 90 Tage) kommen **ohne jedes `utm`** und mit einem Warenkorb insgesamt:
Das sind Programme mit gefälschtem Social-Verweis, nicht Menschen aus Beiträgen.

## 2. Bezahlte Werbung seit dem Kampagnenstart am 5.12.

| Quelle | Sitzungen | Körbe | **Käufe** |
|---|---:|---:|---:|
| TikTok bezahlt | 441 | 0 | **0** |
| Google `cpc` | 174 | 4 | **0** |
| Instagram bezahlt | 48 | 0 | **0** |
| Bing `cpc` | 44 | 0 | **0** |
| Facebook / Meta / ig bezahlt | 33 | 0 | **0** |
| Shop-Kampagne | 6 | 0 | **0** |
| **zusammen** | **746** | **4** | **0** |

Mit der Kaufquote des ChatGPT-Kanals (14 Käufe aus 1 506 Besuchen) wären aus 746 bezahlten
Besuchen rund **sieben Käufe** zu erwarten gewesen. Es waren null.

## 3. 🚨 Gegenprobe an jeder einzelnen Bestellung — die Käufe verstecken sich nicht
Die Kanalstatistik könnte täuschen, wenn Shopify Käufe aus der Kampagne unter «direkt»
einsortiert. Darum **jede der 19 Bestellungen seit dem 5.12. einzeln gelesen**
(`customerJourneySummary`, erste **und** letzte Berührung):

| erste Berührung | Bestellungen |
|---|---:|
| direkt | 7 |
| chatgpt.com | 6 |
| Google (organisch und `product_sync`) | 3 |
| keine Wegdaten vorhanden | 3 |

**Keine einzige Bestellung hat Facebook, Instagram, Meta oder TikTok in ihrem Weg** — weder
bei der ersten noch bei der letzten Berührung. `firstVisit` zeigt die *erste* Berührung
überhaupt; käme ein Kauf aus der Kampagne, stünde Meta genau dort.
**Einschränkung:** bei 3 von 19 fehlen die Wegdaten ganz. Mehr als diese drei können es
rechnerisch nicht sein, und auch die sind unwahrscheinlich.

## 4. Die Kosten — und eine Prämisse, die nicht mehr stimmt
Gemessene Werbekosten laut `dropship/wachstum/bilanz/2026-12-28.md`:

| | Google | Meta | TikTok | Microsoft | zusammen |
|---|---:|---:|---:|---:|---:|
| 5.12. bis 27.12. | 113.88 | **39.03** | 45.41 | 10.52 | **208.84** |

**Meta hat in diesem Zeitraum CHF 39.03 gekostet, nicht CHF 20 am Tag**, und dieselbe Bilanz
hält fest: «Meta war am 27.12. abends ganz aus.» Die Google-Werbung ist seit dem 28.12.
mit dem Ja des Besitzers pausiert.

**Aber etwas läuft wieder:** Meta-Sitzungen je Tag, letzte drei Wochen —
18.12.: 48 · 25.12.: 3 · 26.12.: 13 · 1.1.: 1 · **2.1.: 17**.
Seit dem 28.12. sind es 19 als *bezahlt* markierte Meta-Sitzungen, mit **0 Körben und
0 Käufen**. Ob und was das kostet, ist **von hier nicht messbar** — diese Sitzung hat keinen
Zugang zum Meta-Werbekonto.

## Empfehlung (entscheiden muss der Besitzer)
Die bezahlte Werbung hat seit dem 5.12. bei 746 Besuchen **keinen einzigen Kauf** gebracht,
und die Gegenprobe an den Bestellungen schliesst versteckte Käufe so gut wie aus. Google ist
bereits pausiert. **Naheliegend wäre, Meta und TikTok ebenso zu pausieren** und das Geld
dorthin zu lenken, wo nachweislich gekauft wird: ChatGPT (6 Käufe aus 19) und Google
organisch (3 aus 19).

Vorher sollte jemand mit Zugang zum Meta-Konto nachsehen, **ob dort seit dem 1.1. wieder
etwas läuft und mit welchem Budget** — das ist die einzige offene Zahl.
