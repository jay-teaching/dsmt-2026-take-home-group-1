from typing import Any

import pytest

from backend import Customer
from frontend_lib.frontend_payload import CONTRACTS, build_payload


def make_payload(**overrides):
    """Build a payload from a valid baseline customer, overriding some fields."""
    values: dict[str, Any] = {
        "tenure": 12,
        "monthly_charges": 70.5,
        "has_tech_support": False,
        "contract": CONTRACTS[0],
        "paperless_billing": True,
    }
    return build_payload(**(values | overrides))


@pytest.mark.parametrize("contract", CONTRACTS)
def test_payload_is_accepted_by_api_schema(contract):
    """Every contract choice yields a body the backend model validates."""
    Customer.model_validate(make_payload(contract=contract))


@pytest.mark.parametrize(
    ("contract", "one_year", "two_year"),
    [(CONTRACTS[0], 0, 0), (CONTRACTS[1], 1, 0), (CONTRACTS[2], 0, 1)],
)
def test_contract_is_one_hot_encoded(contract, one_year, two_year):
    """Contract maps to at most one dummy, month-to-month being the baseline."""
    payload = make_payload(contract=contract)

    assert (payload["1year_contract"], payload["2year_contract"]) == (
        one_year,
        two_year,
    )


@pytest.mark.parametrize("flag", [True, False])
def test_booleans_become_binary_ints(flag):
    """Checkbox values are sent as 0 or 1, as the model was trained on."""
    payload = make_payload(has_tech_support=flag, paperless_billing=flag)

    assert payload["techsupport"] == payload["PaperlessBilling"] == int(flag)


def test_unknown_contract_is_rejected():
    """A contract outside the known choices fails loudly instead of defaulting."""
    with pytest.raises(ValueError, match="Unknown contract"):
        make_payload(contract="not a contract")
