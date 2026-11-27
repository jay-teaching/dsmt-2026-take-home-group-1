"""Turn frontend form values into the JSON body expected by `POST /predict`.

Kept free of Streamlit and HTTP so the mapping can be unit tested on its own
"""

from typing import Literal

Contract = Literal["Month-to-Month", "One Year", "Two Year"]

CONTRACTS: tuple[Contract, ...] = ("Month-to-Month", "One Year", "Two Year")


def build_payload(
    *,
    tenure: int,
    monthly_charges: float,
    has_tech_support: bool,
    contract: Contract,
    paperless_billing: bool,
) -> dict[str, int | float]:
    """Map form values to the API field aliases of the six-feature model.

    The contract choice is one-hot encoded against month-to-month, the
    baseline the model was trained with, and booleans become 0 or 1
    """
    if contract not in CONTRACTS:
        raise ValueError(f"Unknown contract: {contract!r}")

    return {
        "tenure": tenure,
        "monthly": monthly_charges,
        "techsupport": int(has_tech_support),
        "1year_contract": int(contract == CONTRACTS[1]),
        "2year_contract": int(contract == CONTRACTS[2]),
        "PaperlessBilling": int(paperless_billing),
    }
