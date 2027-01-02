# Tabellenblock aus Kopf und Zeilen bauen, gleich wie grhtml.py: bau(['Brust','Länge'],[['S','84','92'],…])
import html
TH='<th style="text-align:left;font-weight:600;padding:6px 10px 6px 0;border-bottom:1px solid #ece7de;vertical-align:bottom;">'
TD='<td style="padding:6px 10px 6px 0;border-bottom:1px solid #ece7de;white-space:nowrap;">'
def bau(K,Z):
    fl=any('flach' in k for k in K)
    o='<!-- lx-groesse-v1 --><div class="lx-groesse" style="margin:16px 0;">\n<h4>Grössentabelle in cm</h4>\n<div style="overflow-x:auto;"><table style="border-collapse:collapse;width:100%;font-size:14px;line-height:1.45;">\n<tr>'+TH+'Grösse</th>'+''.join(TH+k+'</th>' for k in K)+'</tr>\n'
    for r in Z:o+='<tr>'+TD+'<strong>'+html.escape(r[0])+'</strong></td>'+''.join(TD+w.replace('.',',')+'</td>' for w in r[1:])+'</tr>\n'
    return o+'</table></div>\n<p style="font-size:13px;margin:6px 0 0;">'+('«Flach» heisst: Das Kleidungsstück liegt flach und wird einmal quer gemessen. Verdopple den Wert für den Umfang. ' if fl else '')+'Masse laut Hersteller, von Hand gemessen. Abweichungen von 1 bis 3 cm sind möglich.</p>\n</div>'
