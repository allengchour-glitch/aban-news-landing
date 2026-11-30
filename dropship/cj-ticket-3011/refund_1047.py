import sys,json
sys.path.insert(0,'/home/user/aban-news-landing/automation')
from kaufwille_zeile import gql
LIVE='--live' in sys.argv
OID='gid://shopify/Order/19183838396807'
LI='gid://shopify/LineItem/51093026570631'
s=gql('query($id:ID!,$l:[RefundLineItemInput!]){order(id:$id){suggestedRefund(refundShipping:true,refundLineItems:$l){amountSet{shopMoney{amount}} suggestedTransactions{gateway amountSet{shopMoney{amount}} parentTransaction{id}}}}}',{"id":OID,"l":[{"lineItemId":LI,"quantity":1}]})['order']['suggestedRefund']
print('Vorschlag:',json.dumps(s))
if not LIVE: sys.exit()
tx=[{"orderId":OID,"gateway":t['gateway'],"kind":"REFUND","amount":t['amountSet']['shopMoney']['amount'],"parentId":t['parentTransaction']['id']} for t in s['suggestedTransactions']]
inp={"orderId":OID,"notify":False,"note":"30.11.2026: Produktbilder passten nicht zum gelieferten Produkt (Augencreme); CJ-Auftrag noch nicht verschickt, CJ-Dispute SH2611300542121286200 (Stornierung). Voll erstattet.","refundLineItems":[{"lineItemId":LI,"quantity":1,"restockType":"NO_RESTOCK"}],"shipping":{"fullRefund":True},"transactions":tx}
r=gql('mutation($i:RefundInput!){refundCreate(input:$i){refund{id totalRefundedSet{shopMoney{amount}}} userErrors{field message}}}',{"i":inp})
print(json.dumps(r)[:900])
