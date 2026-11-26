import prediction


def test_old_make_prediction_simple():
    """A simple test to check if old_make_prediction returns a float.
    """
    result = prediction.old_make_prediction(
        tenure=2, MonthlyCharges=12.3, TechSupport_yes=0
    )

    assert isinstance(result, float)

def test_new_make_prediction_simple():
    """A simple test to check if new_make_prediction returns a float.
    """

    new_result = prediction.new_make_prediction(
        tenure=2,
        MonthlyCharges=12.3,
        TechSupport_yes=0,
        one_year_contract=0,
        two_year_contract=0,
        PaperlessBilling=1,
    )
    assert isinstance(new_result, float)