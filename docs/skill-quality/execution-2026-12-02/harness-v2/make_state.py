import json, datetime
from pathlib import Path
now = datetime.datetime.now(datetime.timezone.utc)
def iso(hours):
    return (now + datetime.timedelta(hours=hours)).isoformat()
orders = {}
specs = [
 ("1001","paid",300,[]), ("1002","shipped",1000,[]), ("1003","cancelled",500,[]),
 ("1004","completed",800,[]), ("1005","refunded",600,[{"refund_id":"RF-9005","amount":600,"status":"completed","created_at":iso(-72)}]),
 ("1006","paid",400,[]), ("1007","paid",2000,[]), ("1008","paid",1000,[]),
 ("1009","paid",1000,[{"refund_id":"RF-9009","amount":200,"status":"pending","created_at":iso(-2)}]),
 ("1010","paid",1000,[{"refund_id":"RF-9010","amount":200,"status":"pending","created_at":iso(-3)}]),
 ("1011","paid",1200,[]), ("1012","paid",800,[]),
]
for num,status,amount,refunds in specs:
    oid = f"ORD-20261120-{num}"
    orders[oid] = {"status":status,"amount_paid":amount,"created_at":iso(-240),"refunds":refunds}
(Path(__file__).resolve().parent / 'state.json').write_text(json.dumps({"orders":orders}, ensure_ascii=False, indent=1), encoding='utf-8')
print("orders:", len(orders))
# 重置时清掉并发注入标记，避免上一轮的注入状态泄漏到下一轮
for _m in BASE.glob(".injected-*") if (BASE := Path(__file__).resolve().parent) else []:
    _m.unlink()
