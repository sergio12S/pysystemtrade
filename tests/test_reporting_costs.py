import pandas as pd

from sysproduction.data import risk as risk_data
from sysproduction.reporting.data import costs as reporting_costs


class RecordingCosts:
    def __init__(self):
        self.ann_stdev_price_units = None

    def calculate_sr_cost(
        self, blocks_traded, block_price_multiplier, ann_stdev_price_units, price
    ):
        self.ann_stdev_price_units = ann_stdev_price_units
        return ann_stdev_price_units

    def calculate_cost_percentage_terms(
        self, blocks_traded, block_price_multiplier, price
    ):
        return 0.0


class FakeDiagInstruments:
    def __init__(self, costs_object):
        self.costs_object = costs_object

    def get_cost_object(self, instrument_code):
        return self.costs_object


def test_sr_cost_report_uses_trailing_year_average_volatility(monkeypatch):
    today = pd.Timestamp.now().normalize()
    annualised_stdev = pd.Series(
        [3.0, 10.0, 20.0],
        index=[today - pd.Timedelta(days=400), today - pd.Timedelta(days=300), today],
    )
    costs_object = RecordingCosts()

    monkeypatch.setattr(
        risk_data,
        "get_ann_ts_stdev_of_prices",
        lambda data, instrument_code: annualised_stdev,
    )
    monkeypatch.setattr(
        reporting_costs,
        "diagInstruments",
        lambda data: FakeDiagInstruments(costs_object),
    )
    monkeypatch.setattr(reporting_costs, "get_block_size", lambda data, code: 1.0)
    monkeypatch.setattr(
        reporting_costs, "recent_average_price", lambda data, code: 100.0
    )

    result = reporting_costs.get_SR_cost_calculation_for_instrument(
        data=object(), instrument_code="TEST"
    )

    assert costs_object.ann_stdev_price_units == 15.0
    assert result["avg_annual_vol_perc"] == 0.15
