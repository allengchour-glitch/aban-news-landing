# Mail to CJ Dropshipping support: IOSS for Germany (DRAFT, not sent)

**To:** CJ Dropshipping support (ticket in the CJ portal, mine/sendTicket, or the agent chat)
**From:** info@luxestyle.ch
**Subject:** Shipping to Germany with IOSS: CJ's IOSS (iossType 3) or our own, EUR 3 duty + EUR 2 fee, product identifiers

---

Hello CJ team,

We are LuxeStyle CH, a small Shopify store in Switzerland. Today we only ship to Switzerland and Liechtenstein
with CJ. We are preparing a small test with private customers in Germany (later maybe Austria). All orders would be
under EUR 150 and would be placed through the API.

Before we start we need to understand how CJ handles EU VAT and the new EU customs rules:

1. **CJ's IOSS:** Can we declare our German orders with CJ's IOSS number (in the API this seems to be `iossType = 3`)?
   - Is this available for API orders (your help article says it is not available for orders created manually or via
     Excel/CSV)?
   - Which value do you declare to customs: the price the customer paid in our store, or the price CJ invoices to us?
     We want the VAT to be declared on the real sale price.
   - Your help article mentions a handling fee of 3 % of the VAT. Is that still correct in 2026, and how is the VAT
     itself calculated and charged to us (on the order, or monthly)?
2. **Our own IOSS:** If we get our own IOSS number through an EU intermediary, where do we enter it (API field
   `iossNumber` with `iossType = 2`?), and does every shipping line to Germany support it?
3. **EU customs duty EUR 3 and handling fee EUR 2:** Since 1 July 2026 the EU charges EUR 3 customs duty per tariff
   line, and since 1 November 2026 a EUR 2 handling fee per tariff line, also for IOSS parcels. Who pays these for
   CJ shipments to Germany, and how are they shown on our order (separate fee, included in freight, invoiced later)?
   If an order has two different products, do you charge 2 × (EUR 3 + EUR 2)?
4. **Product identifiers:** Since 1 November 2026 the customs declaration must contain a product identifier. Does CJ
   send a product identifier (SKU or EAN) for each item in the customs declaration? Do we need to provide anything?
5. **Returns:** If a German customer returns an item, can it be sent to a CJ warehouse in Germany, or only back to
   China?
6. **Restrictions:** Which shipping lines to Germany accept IOSS parcels, and are there product categories you do not
   ship to Germany (batteries, watches with button cells, magnets)?

Thank you very much. A short answer per point is enough.

Best regards,
LuxeStyle CH
info@luxestyle.ch
