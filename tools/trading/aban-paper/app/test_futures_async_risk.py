"""Reine Decimal-Risikotests mit künstlichen Quotes; kein Netzwerk und keine Orders."""
from dataclasses import replace
from decimal import Decimal, localcontext
import unittest

from futures_async.risk import Drawdown, Instrument, Quote, RiskConfig, plan_trade, quote_fresh, update_drawdown

D=Decimal


class PositionRiskTests(unittest.TestCase):
    def setUp(self):
        self.quote=Quote('BTCUSDT',D('100'),D('100.02'),D('100'),D('100'),1700000000000,100.0)
        self.instrument=Instrument('BTCUSDT',D('.01'),D('.001'),D('.001'),D('5'))
        self.config=RiskConfig()

    def plan(self,**changes):
        params=dict(quote=self.quote,instrument=self.instrument,config=self.config,equity=D('100'),
                    stop_distance=D('1'),side='BUY',now=100.5)
        params.update(changes)
        return plan_trade(**params)

    def test_spread_belongs_to_executable_long_and_short_stop_distance(self):
        free=replace(self.config,fee_rate=D('0'),slippage_bps=D('0'))
        long=self.plan(config=free)
        short=self.plan(config=free,side='SELL')
        self.assertEqual((long.entry,long.stop,long.target),(D('100.02'),D('99'),D('102.06')))
        self.assertEqual((short.entry,short.stop,short.target),(D('100'),D('101.02'),D('97.96')))
        self.assertEqual(long.quantity,D('.980'));self.assertEqual(short.quantity,D('.980'))
        self.assertEqual(long.target-long.entry,D('2')*(long.entry-long.stop))
        self.assertEqual(short.entry-short.target,D('2')*(short.stop-short.entry))

    def test_fee_and_adverse_slippage_keep_worst_case_loss_below_one_percent(self):
        # Long: Limit100,05, Exit98,9802; Gebühr0,0995151 je Einheit.
        # Short: Entry99,98, Exit101,040204; Gebühr0,100510102 je Einheit.
        for side,loss,expected in [('BUY',D('1.1693151'),D('.855')),('SELL',D('1.160714102'),D('.861'))]:
            with self.subTest(side=side):
                trade=self.plan(side=side)
                self.assertEqual(trade.quantity,expected)
                self.assertLessEqual(trade.quantity*loss,D('1'))
                self.assertGreater((trade.quantity+self.instrument.step_size)*loss,D('1'))

    def test_notional_cap_is_applied_before_quantity_floor_even_with_large_balance(self):
        trade=self.plan(equity=D('10000'))
        self.assertEqual(trade.quantity,D('.999'))
        self.assertLessEqual(trade.quantity*D('100.05'),D('100'))
        self.assertGreater((trade.quantity+D('.001'))*D('100.05'),D('100'))

    def test_tick_and_non_power_of_ten_quantity_steps_are_conservative(self):
        instrument=replace(self.instrument,tick_size=D('.05'),step_size=D('.003'),min_qty=D('.003'))
        trade=self.plan(instrument=instrument,stop_distance=D('1.013'))
        self.assertEqual(trade.entry,D('100.05'));self.assertEqual(trade.stop,D('98.95'))
        self.assertEqual(trade.quantity%instrument.step_size,D('0'))
        for price in (trade.entry,trade.stop,trade.target):self.assertEqual(price%instrument.tick_size,D('0'))
        short=self.plan(instrument=instrument,side='SELL',stop_distance=D('1.013'))
        self.assertEqual(short.entry,D('100'));self.assertEqual(short.stop,D('101.05'))

    def test_minimum_constraints_never_round_an_order_up(self):
        self.assertIsNone(self.plan(instrument=replace(self.instrument,min_qty=D('1'))))
        self.assertIsNone(self.plan(instrument=replace(self.instrument,min_notional=D('90'))))
        self.assertIsNone(self.plan(equity=D('.001')))

    def test_top_of_book_quantity_caps_the_planned_fill(self):
        quote=replace(self.quote,bid_qty=D('.4119'),ask_qty=D('.5559'))
        self.assertEqual(self.plan(quote=quote).quantity,D('.555'))
        self.assertEqual(self.plan(quote=quote,side='SELL').quantity,D('.411'))

    def test_quote_age_future_receipt_spread_and_crossed_book_fail_closed(self):
        for quote,now in [(self.quote,102.001),(replace(self.quote,received_at=101),100),
                          (replace(self.quote,ask=D('101')),100),(replace(self.quote,ask=D('99')),100)]:
            with self.subTest(quote=quote,now=now):self.assertIsNone(self.plan(quote=quote,now=now))
        self.assertIsNotNone(self.plan(now=102.0))

    def test_freshness_is_independent_of_acceptable_spread(self):
        wide=replace(self.quote,ask=D('101'))
        self.assertTrue(quote_fresh(wide,101,self.config))
        self.assertIsNone(self.plan(quote=wide,now=101))

    def test_invalid_domain_inputs_and_numbers_fail_closed(self):
        variants=[{'equity':D('NaN')},{'equity':D('-1')},{'equity':100.0},{'equity':True},
                  {'stop_distance':D('0')},{'stop_distance':D('Infinity')},{'stop_distance':D('1000')},
                  {'side':'LONG'},{'now':float('nan')},{'now':True},{'now':10**1000},
                  {'instrument':replace(self.instrument,symbol='ETHUSDT')},
                  {'instrument':replace(self.instrument,tick_size=D('0'))},
                  {'instrument':replace(self.instrument,step_size=D('NaN'))},
                  {'quote':replace(self.quote,ask_qty=D('0'))},
                  {'quote':replace(self.quote,bid=D('NaN'))},
                  {'quote':replace(self.quote,event_ms=True)},
                  {'quote':replace(self.quote,received_at=float('inf'))}]
        for params in variants:
            with self.subTest(params=params):self.assertIsNone(self.plan(**params))

    def test_invalid_or_above_one_percent_configuration_is_rejected(self):
        for key,value in [('risk_fraction',D('.0101')),('risk_fraction',.01),('daily_drawdown',D('1')),
                          ('max_notional',D('0')),('max_spread_bps',D('-1')),('max_quote_age',0),
                          ('fee_rate',D('NaN')),('slippage_bps',D('10000'))]:
            with self.subTest(key=key):self.assertIsNone(self.plan(config=replace(self.config,**{key:value})))

    def test_global_decimal_precision_cannot_silently_reduce_risk_precision(self):
        expected=self.plan()
        with localcontext() as ctx:
            ctx.prec=4
            self.assertEqual(self.plan(),expected)

    def test_distance_below_calculation_resolution_cannot_create_equal_stop_and_entry(self):
        quote=replace(self.quote,bid=D('100'),ask=D('100'))
        for side in ('BUY','SELL'):
            with self.subTest(side=side):
                self.assertIsNone(self.plan(quote=quote,stop_distance=D('1e-50'),side=side))

    def test_stressed_executable_limit_is_tick_rounded_and_included_in_risk(self):
        instrument=replace(self.instrument,tick_size=D('.05'))
        for side,expected in [('BUY',D('100.10')),('SELL',D('99.95'))]:
            with self.subTest(side=side):
                trade=self.plan(instrument=instrument,side=side)
                self.assertEqual(trade.limit,expected)
                self.assertEqual(trade.limit%instrument.tick_size,D('0'))
                self.assertGreater(trade.limit,min(trade.stop,trade.target))
                self.assertLess(trade.limit,max(trade.stop,trade.target))
                stressed_stop=trade.stop*(D('.9998') if side=='BUY' else D('1.0002'))
                loss=abs(trade.limit-stressed_stop)+D('.0005')*(trade.limit+stressed_stop)
                self.assertLessEqual(trade.quantity*loss,D('1'))
        self.assertIsNone(self.plan(config=replace(self.config,slippage_bps=D('500'))))

    def test_extreme_decimal_precision_is_rejected_instead_of_returning_off_grid_prices(self):
        tiny_tail=D('100.00000000000000000000000000000000000000000000000001')
        self.assertIsNone(self.plan(quote=replace(self.quote,bid=tiny_tail,ask=tiny_tail)))
        huge=D('654146839776880177214286545699417990876144382161555')
        self.assertIsNone(self.plan(quote=replace(self.quote,bid_qty=huge,ask_qty=huge)))

    def test_computed_atr_fraction_is_accepted_without_truncating_the_stop_distance(self):
        distance=D('1.5')/D('14')
        self.assertLess(distance.as_tuple().exponent,-18)
        trade=self.plan(stop_distance=distance)
        self.assertIsNotNone(trade)
        self.assertLessEqual(trade.stop,self.quote.bid-distance)


class DailyDrawdownTests(unittest.TestCase):
    def setUp(self):self.config=RiskConfig()

    def update(self,previous,day,equity):return update_drawdown(previous,day,D(equity),self.config)

    def test_new_high_water_and_exact_three_percent_trigger(self):
        state=self.update(None,'2026-11-21','100')
        self.assertEqual(state,Drawdown('2026-11-21',D('100'),False))
        state=self.update(state,'2026-11-21','120')
        self.assertEqual(state.high,D('120'))
        self.assertFalse(self.update(state,'2026-11-21','116.400001').latched)
        self.assertTrue(self.update(state,'2026-11-21','116.4').latched)

    def test_recovery_and_utc_rollover_keep_a_triggered_latch(self):
        state=self.update(Drawdown('2026-11-21',D('100'),False),'2026-11-21','97')
        self.assertTrue(state.latched)
        recovered=self.update(state,'2026-11-21','150')
        self.assertTrue(recovered.latched);self.assertEqual(recovered.high,D('150'))
        tomorrow=self.update(recovered,'2026-11-22','130')
        self.assertTrue(tomorrow.latched);self.assertEqual(tomorrow.high,D('130'))
        # Reines Zustandsobjekt ist vom Store ohne Verlust rekonstruierbar.
        restored=Drawdown(tomorrow.day,D(str(tomorrow.high)),tomorrow.latched)
        self.assertTrue(self.update(restored,'2026-11-23','140').latched)

    def test_unlatched_day_rollover_resets_daily_high(self):
        state=self.update(Drawdown('2026-11-21',D('100'),False),'2026-11-22','99')
        self.assertEqual(state,Drawdown('2026-11-22',D('99'),False))

    def test_zero_equity_latches_without_division_by_zero(self):
        self.assertTrue(self.update(None,'2026-11-21','0').latched)
        self.assertTrue(self.update(Drawdown('2026-11-21',D('100'),False),'2026-11-21','0').latched)

    def test_gap_beyond_equity_latches_and_never_creates_negative_high_water(self):
        self.assertEqual(self.update(None,'2026-11-21','-10'),Drawdown('2026-11-21',D('0'),True))
        self.assertEqual(self.update(Drawdown('2026-11-21',D('100'),False),'2026-11-21','-10'),
                         Drawdown('2026-11-21',D('100'),True))
        self.assertEqual(self.update(Drawdown('2026-11-21',D('100'),False),'2026-11-22','-10'),
                         Drawdown('2026-11-22',D('0'),True))
        for debt in ('-1e-30','-1e1000010'):
            with self.subTest(debt=debt):
                self.assertEqual(self.update(None,'2026-11-21',debt),Drawdown('2026-11-21',D('0'),True))

    def test_invalid_or_backdated_state_never_returns_an_unlocked_replacement(self):
        old=Drawdown('2026-11-21',D('100'),True)
        for day,equity in [('2026-11-20',D('110')),('2026-11-31',D('100')),('2026-1-1',D('100')),
                           ('2026-11-21',D('NaN')),('2026-11-21',100.0),
                           ('2026-11-21',D('1e1000010'))]:
            with self.subTest(day=day,equity=equity),self.assertRaises(ValueError):
                update_drawdown(old,day,equity,self.config)
        for state in [Drawdown('2026-11-21',D('Infinity'),True),Drawdown('2026-11-21',D('100'),1)]:
            with self.subTest(state=state),self.assertRaises(ValueError):
                self.update(state,'2026-11-21','110')

    def test_unbounded_high_precision_input_cannot_miss_the_exact_drawdown_threshold(self):
        high=D('100.00000000000000000000000000000000000000000000000001')
        with localcontext() as ctx:
            ctx.prec=200
            equity=high*D('.97')
        with self.assertRaises(ValueError):
            update_drawdown(Drawdown('2026-11-21',high,False),'2026-11-21',equity,self.config)

    def test_computed_equity_with_many_fractional_places_is_valid(self):
        equity=D('1')/D('7')
        self.assertLess(equity.as_tuple().exponent,-18)
        self.assertEqual(update_drawdown(None,'2026-11-21',equity,self.config),
                         Drawdown('2026-11-21',equity,False))


if __name__=='__main__':unittest.main()
