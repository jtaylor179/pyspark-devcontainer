"""
Local SparkSession that mirrors Microsoft Fabric Runtime 2.0 (Spark 4.1, Delta 4.2).

The engine (Spark + Delta) is standard open source, so it reproduces Fabric
faithfully. The ONE thing that differs between here and a Fabric notebook is
*where tables live*: locally under a filesystem root, in Fabric under OneLake.
Keep that difference behind `table_path()` and your transformation code ports to
Fabric unchanged.

What this does NOT reproduce (no local emulator exists): OneLake, the Lakehouse
SQL analytics endpoint, workspace/managed catalog, Entra ID auth, and the Fabric
Native Execution Engine. For those, test against a real Fabric workspace.
"""

import os

from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession

# Root for Delta tables.
#   Local:  a filesystem directory (default below).
#   Fabric: point this at your Lakehouse Tables path, e.g.
#           abfss://<workspace>@onelake.dfs.fabric.microsoft.com/<lakehouse>.Lakehouse/Tables
# Override via the FABRIC_LOCAL_STORAGE env var so nothing else has to change.
STORAGE_ROOT = os.environ.get("FABRIC_LOCAL_STORAGE", "/tmp/lakehouse/Tables")


def table_path(table_name: str) -> str:
    """Resolve a table name to its storage path. Swap STORAGE_ROOT for Fabric."""
    return f"{STORAGE_ROOT.rstrip('/')}/{table_name}"


def create_fabric_local_session(app_name: str = "FabricLocalDev") -> SparkSession:
    """
    Build a local SparkSession configured like Fabric Runtime 2.0.

    Mirrors Fabric's defaults: Delta Lake extensions + catalog, UTC timezone,
    and optimized writes. Requires pyspark==4.1.1 and delta-spark==4.2.0
    (see requirements.txt). The first run downloads the matching Delta JARs from
    Maven Central via Ivy, so it needs network access once; they are cached
    under ~/.ivy2 afterwards.
    """
    builder = (
        SparkSession.builder.appName(app_name)
        .master(os.environ.get("SPARK_MASTER", "local[*]"))
        # Delta Lake — identical to the values Fabric sets out of the box.
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        )
        # Fabric standardizes on UTC for session time.
        .config("spark.sql.session.timeZone", "UTC")
        # Fabric enables optimized writes / auto-compaction by default; OSS Delta
        # honors these same keys. Harmless locally, keeps behavior close to Fabric.
        .config("spark.databricks.delta.optimizeWrite.enabled", "true")
        .config("spark.databricks.delta.autoCompact.enabled", "true")
        # Keep local console output readable.
        .config("spark.ui.showConsoleProgress", "false")
    )

    # configure_spark_with_delta_pip pins spark.jars.packages to the Delta JARs
    # matching the installed delta-spark (io.delta:delta-spark_2.13:4.2.0).
    spark = configure_spark_with_delta_pip(builder).getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark
