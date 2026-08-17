"""
Pure DataFrame transformations — the business logic.

These take DataFrames in and return DataFrames out, with no session creation and
no storage paths baked in. That is what makes them portable: the exact same
functions run in a Fabric notebook against OneLake tables. Test them directly
(see test_transformations.py) without touching Delta or storage.
"""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def revenue_by_status(orders: DataFrame) -> DataFrame:
    """Total order amount per status, highest revenue first."""
    return (
        orders.groupBy("status")
        .agg(F.sum("amount").alias("total_revenue"))
        .orderBy(F.col("total_revenue").desc())
    )
