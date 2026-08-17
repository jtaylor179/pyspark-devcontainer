# Local Microsoft Fabric dev harness

A minimal, **verified** local environment that mirrors **Microsoft Fabric Runtime 2.0**
(the current GA runtime) for building and unit-testing PySpark + Delta Lake
transformations offline — before you run them in a Fabric notebook or Spark Job
Definition.

## What this simulates (and what it can't)

You can faithfully reproduce the Fabric **engine**. You cannot reproduce the Fabric
**platform** — no local emulator exists for it.

| Layer | Local parity | Notes |
|---|---|---|
| Spark 4.1 engine | ✅ | Standard OSS Spark |
| Delta Lake 4.2 (ACID, MERGE, time travel, SQL) | ✅ | Full OSS Delta |
| DataFrame / Spark SQL API | ✅ | Identical |
| Python 3.13 / Java 21 | ✅ | Matches Fabric 2.0 |
| **OneLake storage** | ❌ | No emulator. Use a real workspace |
| **`abfss://` ADLS Gen2** | ❌ | Not reliably emulable (Azurite ≠ OneLake) |
| Lakehouse SQL endpoint, managed catalog, Entra auth | ❌ | Cloud-only |
| Native Execution Engine (Velox) | ❌ | Fabric-proprietary |

The takeaway: **keep your logic in pure DataFrame functions and keep storage paths
behind a single variable.** Then the only thing that changes between local and
Fabric is a path string.

## Version pinning (Fabric Runtime 2.0)

| Component | This harness | Fabric Runtime 2.0 |
|---|---|---|
| Apache Spark | 4.1.1 | 4.1 |
| Delta Lake | 4.2.0 | 4.2 |
| Python | 3.13 | 3.13 |
| Java | 21 | 21 |
| Scala | 2.13 | 2.13 |

> **Do not bump `pyspark` past 4.1.1.** `delta-spark 4.2.0` declares
> `pyspark<=4.1.1,>=4.0.1`; `pyspark` 4.1.2 / 4.2.0 are incompatible. The absolute
> latest Spark (4.2.0) has **no** Delta release yet, which is why "latest that
> actually works together" is Spark 4.1 + Delta 4.2 — and that is exactly what
> Fabric 2.0 ships.

## Prerequisites

- **Java 17 or 21** on your `PATH` (Spark 4.1 requires Java 17+; Fabric uses 21)
- **Python 3.10+** (3.13 to match Fabric)

## Setup

```bash
cd fabric-local
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
```

## Run the demo

Exercises write → read → transform → MERGE → time travel → SQL against a local
Delta table:

```bash
./.venv/bin/python example_pipeline.py
```

The first run downloads the Delta JARs from Maven (cached afterward under `~/.ivy2`).

## Run the tests

```bash
./.venv/bin/python -m pytest
```

## Files

| File | Purpose |
|---|---|
| `fabric_session.py` | Builds a Fabric-parity local `SparkSession`; `table_path()` is the local↔Fabric seam |
| `transformations.py` | Pure DataFrame logic — ports to Fabric unchanged |
| `example_pipeline.py` | End-to-end Delta demo |
| `conftest.py` | Session-scoped `spark` pytest fixture |
| `test_transformations.py` | Example transformation unit tests (chispa) |
| `requirements.txt` | Pinned versions (load-bearing — see note above) |

## Promoting code to Fabric

1. Point storage at your Lakehouse instead of local disk:
   ```bash
   export FABRIC_LOCAL_STORAGE="abfss://<workspace>@onelake.dfs.fabric.microsoft.com/<lakehouse>.Lakehouse/Tables"
   ```
   In a Fabric notebook you don't create a session at all — Fabric provides `spark` —
   so import `transformations.py` and call your functions directly.
2. Your `transformations.py` functions need **no changes**.
3. Test anything platform-specific (OneLake, SQL endpoint, permissions) in a real
   Fabric workspace — there is no faithful local substitute.
