FROM sales
SHOW orders, customers, net_sales
WHERE billing_country IN ('Switzerland', 'Liechtenstein') AND traffic_type = 'organic'
GROUP BY referring_channel
SINCE 2026-11-10 UNTIL 2026-12-09
ORDER BY orders DESC
LIMIT 15
