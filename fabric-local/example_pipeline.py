"""
End-to-end demo of Fabric-compatible Delta Lake operations, run locally.

Exercises the full Delta feature set Fabric gives you — write, read, ACID MERGE,
and time travel — all against a local Delta table. The transformation step uses
the same `revenue_by_status` function you would call in a Fabric notebook.

Run:  python example_pipeline.py
"""

from delta.tables import DeltaTable

from fabric_session import create_fabric_local_session, table_path
from transformations import revenue_by_status


def main() -> None:
    spark = create_fabric_local_session("fabric-local-demo")
    path = table_path("sales_orders")

    # 1. Write a Delta table.
    orders = spark.createDataFrame(
        [("1001", "OrderPlaced", 129.50), ("1002", "OrderShipped", 45.00)],
        ["order_id", "status", "amount"],
    )
    orders.write.format("delta").mode("overwrite").save(path)

    # 2. Read it back and run a transformation (this logic ports to Fabric as-is).
    read_back = spark.read.format("delta").load(path)
    print("== revenue_by_status ==")
    revenue_by_status(read_back).show()

    # 3. ACID MERGE / upsert — update one row, insert another.
    updates = spark.createDataFrame(
        [("1002", "OrderDelivered", 45.00), ("1003", "OrderPlaced", 260.00)],
        ["order_id", "status", "amount"],
    )
    (
        DeltaTable.forPath(spark, path)
        .alias("target")
        .merge(updates.alias("source"), "target.order_id = source.order_id")
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute()
    )
    print("== after merge ==")
    spark.read.format("delta").load(path).orderBy("order_id").show()

    # 4. Time travel — read the pre-merge snapshot (version 0).
    print("== version 0 (time travel) ==")
    spark.read.format("delta").option("versionAsOf", 0).load(path).orderBy(
        "order_id"
    ).show()

    # 5. Spark SQL over a registered Delta table (Fabric-style catalog access).
    spark.sql(
        f"CREATE TABLE IF NOT EXISTS sales_orders USING DELTA LOCATION '{path}'"
    )
    print("== SQL: revenue by status ==")
    spark.sql(
        "SELECT status, SUM(amount) AS total_revenue "
        "FROM sales_orders GROUP BY status ORDER BY total_revenue DESC"
    ).show()

    spark.stop()
    print("Local Fabric-compatible Delta write/read/merge/time-travel completed.")


if __name__ == "__main__":
    main()
