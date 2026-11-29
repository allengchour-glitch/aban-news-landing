#!/usr/bin/env python3
"""Daytrading-Papierkonto und optionale Binance-Spot-Leseansicht; keine Echtgeld-Orders."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser
import json
import secrets
from urllib.parse import urlsplit, parse_qs
from daytrading_autobot import CONTROL_ACTIONS, PaperService
from daytrading_markets import discover_markets
from daytrading_catalog import market_catalog
from daytrading_observation import ObservationSources
from daytrading_sources import ContextSources
from daytrading_binance_read import BinanceRead
from t4_vorbereiten import setup_status

HIER = Path(__file__).resolve().parent
DATEIEN = {"/": ("daytrading.html", "text/html"),
           "/daytrading_kern.js": ("daytrading_kern.js", "text/javascript"),
           "/daytrading_ui.js": ("daytrading_ui.js", "text/javascript")}
DATEIEN.update({"/daytrading_catalog_ui.js": ("daytrading_catalog_ui.js", "text/javascript"),"/daytrading_trade_overview.js": ("daytrading_trade_overview.js", "text/javascript"),
                "/daytrading_value.js": ("daytrading_value.js", "text/javascript"),
                "/daytrading_value_ui.js": ("daytrading_value_ui.js", "text/javascript"),
                "/daytrading_observation_ui.js": ("daytrading_observation_ui.js", "text/javascript"),
                "/daytrading_observation.css": ("daytrading_observation.css", "text/css"),
                "/daytrading_money.css": ("daytrading_money.css", "text/css"),
                "/daytrading_trades_ui.js": ("daytrading_trades_ui.js", "text/javascript"),
                "/daytrading_workspace_ui.js": ("daytrading_workspace_ui.js", "text/javascript"),
                "/daytrading_decisions.js": ("daytrading_decisions.js", "text/javascript"),
                "/daytrading_decisions_ui.js": ("daytrading_decisions_ui.js", "text/javascript"),
                "/daytrading_desk.js": ("daytrading_desk.js", "text/javascript"),
                "/daytrading_desk_ui.js": ("daytrading_desk_ui.js", "text/javascript"),
                "/daytrading_t4_ui.js": ("daytrading_t4_ui.js", "text/javascript"),
                "/daytrading_binance_ui.js": ("daytrading_binance_ui.js", "text/javascript"),
                "/daytrading_performance_ui.js": ("daytrading_performance_ui.js", "text/javascript"),
                "/daytrading_settings_ui.js": ("daytrading_settings_ui.js", "text/javascript"),
                "/daytrading_scalping.js": ("daytrading_scalping.js", "text/javascript"),
                "/daytrading_scalping_ui.js": ("daytrading_scalping_ui.js", "text/javascript"),
                "/daytrading_positions_ui.js": ("daytrading_positions_ui.js", "text/javascript"),
                "/daytrading_autobot_ui.js": ("daytrading_autobot_ui.js", "text/javascript"),
                "/daytrading_quality.js": ("daytrading_quality.js", "text/javascript"),
                "/daytrading_quality_ui.js": ("daytrading_quality_ui.js", "text/javascript"),
                "/strategie-pruefstand.json": ("strategie-pruefstand.json", "application/json"),
                "/daytrading_context.js": ("daytrading_context.js", "text/javascript"),
                "/daytrading_context_ui.js": ("daytrading_context_ui.js", "text/javascript"),
                "/daytrading.css": ("daytrading.css", "text/css"),
                "/daytrading_charts.js": ("daytrading_charts.js", "text/javascript"),
                "/daytrading_curve.js": ("daytrading_curve.js", "text/javascript"),
                "/daytrading_forward.js": ("daytrading_forward.js", "text/javascript"),
                "/daytrading_forward_ui.js": ("daytrading_forward_ui.js", "text/javascript"),
                "/daytrading_vergleich.js": ("daytrading_vergleich.js", "text/javascript"),
                "/daytrading_live.js": ("daytrading_live.js", "text/javascript"),
                "/daytrading_state.js": ("daytrading_state.js", "text/javascript"),
                "/strategie-vergleich.json": ("strategie-vergleich.json", "application/json")})


def check_paper_worker(service):
    """Ein beendeter Bot darf keinen scheinbar gesunden HTTP-Dienst zurücklassen."""
    if service is not None and (service.thread is None or not service.thread.is_alive()):
        # Kein shutdown() im serve_forever-Thread: dessen Warteschleife würde blockieren.
        # Pause, Stop, fehlende Signale und Anbieterwartefristen beenden den Worker nicht.
        raise RuntimeError('Papierbot-Arbeitsschleife beendet. Prozess wird für den Dienstneustart geschlossen.')


class Seite(BaseHTTPRequestHandler):
    context_sources = ContextSources()
    observation_sources = ObservationSources(enabled=False)
    binance_read = BinanceRead()
    autobot = None
    autobot_error = 'Papierdienst nicht gestartet.'
    control_token = secrets.token_urlsafe(32)

    def local_request(self):
        port = self.server.server_port
        host = self.headers.get('Host', '').lower()
        origin = self.headers.get('Origin')
        return (host in (f'127.0.0.1:{port}', f'localhost:{port}') and
                self.headers.get('Sec-Fetch-Site') != 'cross-site' and
                (origin is None or origin == 'http://' + host))

    def send_json(self, data, code=200):
        raw = json.dumps(data, ensure_ascii=False, allow_nan=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        if not self.local_request() or self.headers.get('Origin') != 'http://' + self.headers.get('Host', ''):
            self.send_error(403); return
        if self.path != '/api/autobot/control':
            self.send_error(404); return
        if not secrets.compare_digest(self.headers.get('X-Autobot-Token', ''), self.control_token):
            self.send_error(403); return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 1 <= size <= 128 or self.headers.get('Content-Type') != 'application/json':
                raise ValueError('Ungültige Anfrage.')
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                raise ValueError('Ungültige Steuerung.')
            if data.get('action') == 'parallel':
                if set(data) != {'action','maxPositions'} or type(data['maxPositions']) is not int or not 1 <= data['maxPositions'] <= 8:
                    raise ValueError('Ungültige Parallelgrenze.')
            elif set(data) != {'action'} or data['action'] not in CONTROL_ACTIONS:
                raise ValueError('Unbekannte Steuerung.')
        except (ValueError, TypeError):
            self.send_error(400); return
        if not self.autobot:
            self.send_json({'error': self.autobot_error}, 503); return
        try:
            self.send_json(self.autobot.set_parallelism(data['maxPositions']) if data['action']=='parallel' else self.autobot.command(data['action']))
        except Exception:
            self.send_json({'error': 'Steuerung fehlgeschlagen; Dienststatus prüfen.'}, 503)

    def do_GET(self):
        host = self.headers.get("Host", "").lower()
        port = self.server.server_port
        if host not in (f"127.0.0.1:{port}", f"localhost:{port}"):
            self.send_error(403)
            return
        if self.path == '/api/markets/catalog':
            if not self.local_request():
                self.send_error(403);return
            self.send_json(market_catalog(self.autobot.symbols if self.autobot else (),getattr(self,'market_scan_error',None)));return
        if urlsplit(self.path).path == '/api/markets/observation':
            if not self.local_request():
                self.send_error(403);return
            try:
                query=parse_qs(urlsplit(self.path).query,strict_parsing=True,keep_blank_values=True)
                if set(query)!={'symbol','range'} or any(len(values)!=1 for values in query.values()):
                    raise ValueError('Ungültige Kursauswahl.')
                data=self.observation_sources.get(query['symbol'][0],query['range'][0])
            except (ValueError,KeyError):
                self.send_error(400);return
            except Exception:
                self.send_json({'error':'Marktbeobachtung nicht bestätigt. Später erneut prüfen.'},503);return
            self.send_json(data);return
        if self.path == '/api/plus500/setup':
            if not self.local_request():
                self.send_error(403); return
            self.send_json(setup_status()); return
        if self.path == '/api/binance/account':
            if not self.local_request():
                self.send_error(403); return
            self.send_json(self.binance_read.snapshot()); return
        if self.path.startswith('/api/autobot'):
            if not self.local_request():
                self.send_error(403); return
            url = urlsplit(self.path)
            if url.path == '/api/autobot' and not url.query:
                data = self.autobot.status() if self.autobot else {'available': False, 'error': self.autobot_error}
                self.send_json({**data, 'controlToken': self.control_token}); return
            if url.path == '/api/autobot/performance' and not url.query and self.autobot:
                try:self.send_json(self.autobot.performance())
                except Exception:self.send_json({'error':'Abschlussbericht nicht vollständig berechenbar. Journal prüfen.'},503)
                return
            if url.path == '/api/autobot/trades' and self.autobot:
                try:
                    query=parse_qs(url.query,strict_parsing=True,keep_blank_values=True)
                    if set(query)-{'before','through'} or any(len(v)!=1 for v in query.values()):raise ValueError('Ungültige Abschlussabfrage.')
                    data=self.autobot.trade_page(**{key:int(value[0]) for key,value in query.items()})
                except ValueError:
                    self.send_error(400);return
                except Exception:
                    self.send_json({'error':'Abschlüsse nicht bestätigt. Dienst und Journal prüfen.'},503);return
                self.send_json(data);return
            if url.path == '/api/autobot/configuration' and self.autobot:
                try:
                    query=parse_qs(url.query,strict_parsing=True)
                    if set(query)!={'hash'} or len(query['hash'])!=1:raise ValueError('Ungültige Abfrage.')
                    data=self.autobot.configuration(query['hash'][0])
                except ValueError:
                    self.send_error(400);return
                except RuntimeError:
                    self.send_json({'error':'Konfigurationsarchiv konnte nicht bestätigt werden.'},503);return
                if data is None:
                    self.send_error(404);return
                self.send_json(data);return
            if url.path == '/api/autobot/journal' and self.autobot:
                try:
                    query = parse_qs(url.query, strict_parsing=True)
                    if set(query) - {'after'} or len(query.get('after', ['0'])) != 1:
                        raise ValueError('Ungültiger Cursor.')
                    after = int(query.get('after', ['0'])[0])
                    if not 0 <= after <= 9223372036854775807:
                        raise ValueError('Ungültiger Cursor.')
                except ValueError:
                    self.send_error(400); return
                self.send_json(self.autobot.journal_page(after)); return
            self.send_error(404); return
        if self.path == '/api/market-context':
            if self.headers.get('Sec-Fetch-Site') == 'cross-site':
                self.send_error(403)
                return
            daten = json.dumps(self.context_sources.get(), ensure_ascii=False, allow_nan=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(daten)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            self.wfile.write(daten)
            return
        datei = DATEIEN.get(self.path)
        if datei is None:
            self.send_error(404)
            return
        daten = (HIER / datei[0]).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", datei[1] + "; charset=utf-8")
        self.send_header("Content-Length", str(len(daten)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self' https://data-api.binance.vision; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(daten)

    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binance-live-anzeige", action="store_true", help="Echte Spot-Kontodaten nur lesen; lokale BINANCE_READ_API_KEY/SECRET")
    parser.add_argument("--kein-browser", action="store_true")
    parser.add_argument("--port", type=int, default=8767)
    parser.add_argument('--ohne-umfeldquellen', action='store_true', help='Externe Umfeld- und Beobachtungsquellen für Offline-Prüfungen deaktivieren')
    parser.add_argument('--ohne-autobot', action='store_true', help='Papierdienst für reine Browser-/Offline-Prüfungen deaktivieren')
    parser.add_argument('--autobot-starten', action='store_true', help='Papier-Autobot beim Öffnen aktivieren; ausschließlich Spielgeld')
    parser.add_argument('--autobot-profil', choices=('standard','scalping-v1','scalping-aggressiv-v1','scalping-risiko-v1'), default='standard', help='Getrenntes Papierprofil, keine echten Orders')
    capacity_flags=parser.add_mutually_exclusive_group()
    parser.add_argument('--breiter-markt',action='store_true',help='Beim Start bis zu zwölf liquide USDT-Märkte aus 20 Kandidaten wählen; Papierhandel')
    parser.add_argument('--mehr-coins',action='store_true',help='Papiermärkte um SOL, BNB, XRP und DOGE erweitern; bestehende Bücher erhalten')
    capacity_flags.add_argument('--papier-maximum',action='store_true',help='Daueranalyse, acht Papierplätze und Startwunsch gemeinsam speichern')
    capacity_flags.add_argument('--parallel-trades', type=int, choices=range(1,9), default=None, help='Maximal gleichzeitige Papierpositionen; sonst gespeicherte Grenze')
    analysis_flags=parser.add_mutually_exclusive_group()
    analysis_flags.add_argument('--daueranalyse',dest='continuous',action='store_const',const=True,default=None,help='Auch ohne neue Einstiege laufend analysieren')
    analysis_flags.add_argument('--keine-daueranalyse',dest='continuous',action='store_const',const=False,help='Analyse nur bei aktiver Automatik/Positionen')
    parser.add_argument('--autobot-db', type=Path, help='Getrennte SQLite-Datei des Papierdienstes')
    args = parser.parse_args()
    if args.papier_maximum and args.ohne_autobot:
        parser.error("--papier-maximum erfordert den Papierdienst; --ohne-autobot entfernen.")
    if args.papier_maximum and args.continuous is False:
        parser.error("--papier-maximum lässt sich nicht mit --keine-daueranalyse kombinieren.")
    Seite.binance_read = BinanceRead(enabled=args.binance_live_anzeige)
    Seite.context_sources = ContextSources(enabled=not args.ohne_umfeldquellen)
    Seite.observation_sources = ObservationSources(enabled=not args.ohne_umfeldquellen)
    service = None
    with ThreadingHTTPServer(("127.0.0.1", args.port), Seite) as server:
        if not args.ohne_autobot:
            try:
                selected=None;scan_retry_until=0;Seite.market_scan_error=None
                if args.breiter_markt:
                    try:selected=discover_markets()
                    except Exception as scan_failure:
                        scan_retry_until=getattr(scan_failure,'retry_until',0)
                        Seite.market_scan_error='Marktscan nicht bestätigt: bekannte Papierkonten weiter überwachen, neue Einstiege pausiert. Anbieter-Wartefristen beachten.'
                service = PaperService(profile=args.autobot_profil, continuous=args.continuous, more_coins=args.mehr_coins, symbols=selected, **({'db_path': args.autobot_db} if args.autobot_db else {}))
                if args.parallel_trades is not None:
                    service.set_parallelism(args.parallel_trades)
                if Seite.market_scan_error:
                    service.market_data.retry_until=max(service.market_data.retry_until,scan_retry_until)
                    service.command('pause')
                elif args.papier_maximum:
                    service.command('full-paper')
                elif args.autobot_starten:
                    service.command('start')
                service.start_thread()
                Seite.autobot = service
            except Exception as error:
                if service:
                    service.close()
                    service = None
                Seite.autobot = None
                Seite.autobot_error = str(error) if isinstance(error, RuntimeError) else 'Papierdienst nicht verfügbar: lokale Datenbank prüfen.'
                print(Seite.autobot_error)
                if args.kein_browser:
                    raise RuntimeError('Papierdienst konnte nicht starten. Hintergrundprozess beendet; Dienstprotokoll prüfen.') from None
        adresse = f"http://127.0.0.1:{server.server_port}"
        modus = "ECHTE SPOT-LESEANSICHT · keine Orders" if args.binance_live_anzeige else "NUR SPIELGELD"
        print(f"Daytrading · {modus} · {adresse}")
        if not args.kein_browser:
            webbrowser.open(adresse)
        try:
            server.service_actions = lambda: check_paper_worker(service)
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            if service:
                service.close()


if __name__ == "__main__":
    main()
