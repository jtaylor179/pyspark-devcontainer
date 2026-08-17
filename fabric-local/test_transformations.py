"""
Unit tests for pure transformations.

These need only a SparkSession and in-memory DataFrames — no Delta, no storage —
so they are fast and run identically here and in Fabric. This is the pattern to
follow: keep logic in pure functions (transformations.py) and assert on their
output with chispa's DataFrame equality.
"""

from chispa import assert_df_equality

from transformations import revenue_by_status


def test_revenue_by_status(spark):
    orders = spark.createDataFrame(
        [
            ("1001", "OrderPlaced", 100.0),
            ("1002", "OrderPlaced", 50.0),
            ("1003", "OrderShipped", 25.0),
        ],
        ["order_id", "status", "amount"],
    )

    result = revenue_by_status(orders)

    expected = spark.createDataFrame(
        [("OrderPlaced", 150.0), ("OrderShipped", 25.0)],
        ["status", "total_revenue"],
    )
    assert_df_equality(result, expected, ignore_row_order=True)


def test_revenue_by_status_empty(spark):
    empty = spark.createDataFrame(
        [], "order_id STRING, status STRING, amount DOUBLE"
    )

    result = revenue_by_status(empty)

    assert result.columns == ["status", "total_revenue"]
    assert result.count() == 0
