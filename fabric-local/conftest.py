"""
Shared pytest fixtures for Fabric-compatible PySpark transformation tests.

The `spark` fixture is session-scoped: one local SparkSession is created for the
whole test run (SparkSession startup is expensive, ~seconds), then torn down.
"""

import pytest

from fabric_session import create_fabric_local_session


@pytest.fixture(scope="session")
def spark():
    spark = create_fabric_local_session("fabric-local-tests")
    yield spark
    spark.stop()
