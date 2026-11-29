"""Marktumfang und fehlende Anbindungen klar ausweisen; keine Ausführung."""
from daytrading_markets import SUPPORTED_SYMBOLS

STOCKS=(('AAPL','Apple'),('MSFT','Microsoft'),('NVDA','Nvidia'),('AMZN','Amazon'),('GOOGL','Alphabet'),('META','Meta'),('TSLA','Tesla'))
FUTURES=(('MGC','Gold · Micro Gold','rohstoffe'),('MCL','Öl · Micro WTI','rohstoffe'),('MES','S&P 500 · Micro E-mini','indizes'),('MNQ','Nasdaq-100 · Micro E-mini','indizes'))


def market_catalog(active=(),scan_error=None):
    items=[{'symbol':s,'name':s.removesuffix('USDT'),'category':'krypto','currency':'USDT',
            'state':'configured' if s in active else 'candidate',
            'detail':'Im Papierdienst konfiguriert; aktuelle Kurse und Signale separat prüfen.' if s in active else 'Kandidat für öffentlichen Spot-Marktscan; Verfügbarkeit/Umsatz noch nicht bestätigt.',
            'ordersEnabled':False} for s in SUPPORTED_SYMBOLS]
    items.extend({'symbol':s,'name':name,'category':'aktien','currency':'USD','state':'missing-feed','detail':'Öffentliche Kursbeobachtung über Yahoo Finance; möglicherweise verzögert. Broker-Kursanbindung für die Handelsautomatik fehlt.','ordersEnabled':False} for s,name in STOCKS)
    items.extend({'symbol':s,'name':name,'category':category,'currency':'USD','state':'missing-feed',
                  'detail':'Öffentliche Referenzbeobachtung verfügbar; kein Kurs dieses Micro-Kontrakts. Plus500/T4-Handelsanbindung und Datenrechte fehlen weiterhin.','ordersEnabled':False} for s,name,category in FUTURES)
    return {'format':'aban-market-catalog','paperOnly':True,'items':items,'scanError':scan_error,
            'notice':'„Kurs & Statistik“ öffnet die öffentliche Beobachtung. Datenverfügbarkeit und Kurszeit dort prüfen. Aktien und Referenzmärkte handeln hier nicht automatisch; Beobachtung und Papierkonten bleiben getrennt.'}
