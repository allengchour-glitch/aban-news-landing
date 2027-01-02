import json
K=json.load(open('sf_kf.json'));E={
0:'Ein schwarzes Hemd für Herren mit Hemdkragen und verdeckter Knopfleiste. An einer Schulter ist der Stoff ausgeschnitten, darunter fällt eine Rüsche über den Oberarm. Die Ärmel sind lang, der Stoff ist ein Mix aus Baumwolle und Polyester.',
1:'Ein langes, schmales Kleid ohne Ärmel mit rundem Ausschnitt. In der Taille ist ein Stück Stoff ausgespart, sodass etwas Haut zu sehen ist. Es besteht aus Polyester und reicht bis zu den Knöcheln.',
2:'Ein Einteiler mit Neckholder, der im Nacken gehalten wird. Vorne läuft eine Knopfleiste bis zur Taille, die Beine sind unten ausgestellt. Der Stoff aus Polyester liegt eng am Körper an.',
3:'Ein knielanges Etuikleid mit breiten Trägern und herzförmigem Ausschnitt. Im Brustbereich ist ein Polster eingenäht. Das Kleid liegt an und hat eine hohe Taille; der Stoff ist eine Baumwollmischung mit Viskose.',
4:'Ein langes Kleid mit Unterkleid und einer Lage aus durchsichtigem Netzstoff. Die langen Ärmel und die Schulterpartie sind nur aus Netz, der Rest ist blickdicht. Es besteht aus Polyester und liegt eng an.',
5:'Ein bodenlanges Kleid mit langen Ärmeln und breitem U-Boot-Ausschnitt, der bis an die Schultern reicht. Oben ist der Stoff quer gerafft, ab der Taille fällt der Rock weit. Material laut Hersteller: Polyester.',
6:'Eine lange, locker fallende Bluse mit rundem Ausschnitt. Der Saum ist hinten länger als vorne, die Ärmel lassen sich hochkrempeln und mit einem Knopf festhalten. Sie besteht aus leichtem Polyester und kommt in grossen Grössen von 1XL bis 5XL. Die Kette und die Jeans auf den Fotos gehören nicht dazu.',
7:'Ein kurzes Kleid mit langen Ärmeln und tiefem V-Ausschnitt. Vorne läuft eine gekräuselte Naht schräg über das Kleid, der Stoff ist gerafft und liegt eng an. Er besteht aus 95 % Polyester und 5 % Elasthan.',
8:'Ein bodenlanges Strickkleid mit schrägem Ausschnitt: Eine Schulter bleibt frei, die andere ist bedeckt. Die Ärmel sind lang, der Schnitt ist schmal. Material laut Hersteller: Polyester.',
9:'Ein schwarzes Top ohne Ärmel mit grossem, weissem Umlegekragen. Vorne bildet der Kragen einen V-Ausschnitt, am Saum ist das Top leicht ausgestellt. Es besteht aus Polyester. Es gibt eine Grösse; die Tasche auf den Fotos gehört nicht dazu.',
10:'Ein langes Kleid mit blau-weissem Ornamentmuster. Die weiten Ärmel sind am Bündchen gerafft, seitlich hat der Rock einen Schlitz. Es fällt locker und besteht aus Polyester. Die Tasche auf dem Foto gehört nicht dazu.',
11:'Ein langes Kleid mit dünnen Trägern und mehreren Stufen, über und über mit kleinen Blumen bedruckt. Es gibt es in Hellblau und Pink. Material laut Hersteller: Polyester.',
12:'Ein schmales, knielanges Kleid mit U-Boot-Ausschnitt. Die Ärmel sind aus durchsichtigem Netzstoff und enden in doppelten, ausgestellten Volants. Der Stoff des Kleids besteht aus Polyester.',
13:'Ein weites, leichtes Kleid, das an einer Schulter gehalten wird; die andere Schulter bleibt frei. Der Saum ist schräg geschnitten und schwingt beim Gehen mit. Kette und Tasche auf den Fotos gehören nicht dazu.',
14:'Ein langes, schmales Abendkleid mit nur einem Träger: Eine Schulter bleibt frei. Der Stoff aus Polyester ist an der Taille gerafft, im Rock sitzt ein hoher Schlitz.',
15:'Ein figurbetontes Top mit dünnen Trägern, das am Rücken geschnürt wird. Es ist einfarbig und passt für heisse Tage oder zum Ausgehen.',
16:'Ein kurzes Top mit breitem U-Boot-Ausschnitt und kurzen, angeschnittenen Ärmeln. An den Seiten ist der Stoff gerafft und wird mit Bändern gebunden, der Rücken ist tief ausgeschnitten. Es besteht aus Polyester.',
17:'Ein langes Trägerkleid mit Corsagen-Oberteil, das bis zu den Knien eng anliegt und unten ausgestellt ist. Die Träger lassen sich auch über die Oberarme schieben. Der Stoff hat ein eingearbeitetes Muster; Material laut Hersteller: Polyester-Chiffon.',
18:'Ein bodenlanges Kleid aus Chiffon mit einer freien Schulter. Über die andere Schulter fällt eine lange Schärpe aus demselben Stoff. Die Taille ist betont, der Rock weit.',
19:'Ein langes, durchsichtiges Shirt aus Netzstoff. Vorne ist eine zweite Lage schräg über Schulter und Brust drapiert, ein langes Band hängt seitlich herunter. Es besteht aus 95 % Polyester und 5 % Elasthan. Unter dem Netz trägt man am besten ein Top.',
20:'Ein langes, weites Kleid aus Baumwolle mit dünnen Trägern. Die Nähte teilen den Stoff in breite Stufen, oben ist er fein gefältelt. Schmuck und Schuhe auf den Fotos gehören nicht dazu.',
21:'Eine kurze, bauschige Bluse aus einem Baumwollgemisch. Ausschnitt und Saum haben einen Gummizug, die Puffärmel werden mit Bändern gebunden. Den Ausschnitt kannst du auch über die Schultern ziehen. Die Hose auf dem Foto gehört nicht dazu.',
22:'Ein langes, lockeres Kleid aus Chiffon mit grossem Muster. Eine Schulter bleibt frei, auf der anderen Seite fällt ein weiter Ärmel. Es besteht aus Polyester.',
23:'Ein ärmelloser Einteiler mit Stehkragen und asymmetrischem Oberteil: Eine Schulter bleibt frei. Die Beine sind sehr weit geschnitten, in der Taille wird er gebunden. Er besteht aus einem Polyester-Mix.',
24:'Ein langes Kleid mit Blumenmuster, breiten Trägern und eckigem Ausschnitt. In der Taille liegt es an, der Rock fällt in Rüschen. Es besteht aus Polyester.'}
O=[]
for i,k in enumerate(K):O.append({'h':k['h'],'t':k['t'],'zus':'<p>'+E[i]+'</p>' if False else E[i],'pw':'/schulterfrei|Off.?Shoulder|Halterneck|freie[nr]? Schulter|trägerlos|japanisch|europäisch|Baumwoll-Polyester-Mix mit|Cardigan/i'})
json.dump(O,open('sf_mo.json','w'),ensure_ascii=False);print(len(O))
