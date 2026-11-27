# Toolkit 162 — Non-identifying environment fingerprint with a numeric behaviour probe

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

To say a rebuild "should" match a reference you need to know whether the two environments can produce the same float bits. Copying `pip freeze` and `uname -a` into a disclosure leaks machine names and still does not answer that question. This item records only the facts that matter for numeric output and adds a probe that measures the behaviour directly.

## Why it matters for the next edition
Agent-track bundles are rebuilt by an auditor on a different machine. If the rebuilt MERFISH or scRNA prediction differs in the last float bits, the auditor needs to know whether that is expected (different BLAS, different SIMD dispatch) or a real change. A fingerprint with no identifying fields can be published with the submission, and the probe hash lets two machines be compared even if their version strings differ.

## What the tool does
`collect_fingerprint()` returns a flat dict: Python version and implementation, NumPy version, BLAS and LAPACK names from the NumPy build info, the SIMD extensions NumPy found, OS name, machine architecture, byte order, `float_info.epsilon`, CPU count, and six environment variables (`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS`, `PYTHONHASHSEED`). It never reads hostname, user name, home directory or working directory.

`numeric_probe(seed)` builds fixed random arrays and hashes the raw bytes of: float32 and float64 matrix products, a float32 sum of 100,003 values, `log1p(exp(.))` in float32, `sin` of large float64 arguments and `eigvalsh`. Two machines that share the probe digest are likely to reproduce float outputs bit-for-bit.

`compare(ref, other)` classifies each differing key by a policy table (`benign`, `floats_may_change`, `breaks_bytes_possible`) and returns the worst class as the verdict.

The demo compares a synthetic reference (so the output does not depend on the computer running it) against five modified copies.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/162-environment-fingerprint/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "live_fingerprint_fields": [
        "cpu_count",
        "env.MKL_NUM_THREADS",
        "env.NUMEXPR_NUM_THREADS",
        "env.OMP_NUM_THREADS",
        "env.OPENBLAS_NUM_THREADS",
        "env.PYTHONHASHSEED",
        "env.VECLIB_MAXIMUM_THREADS",
        "float.epsilon",
        "numpy.blas",
        "numpy.lapack",
        "numpy.simd_found",
        "numpy.version",
        "platform.machine",
        "platform.system",
        "python.implementation",
        "python.version",
        "sys.byteorder"
      ],
      "live_fingerprint_has_identifying_fields": false,
      "live_digest_hex_chars": 64,
      "probe_ops": [
        "eigvalsh_f64",
        "exp_log_f32",
        "matmul_f32",
        "matmul_f64",
        "sin_f64",
        "sum_f32"
      ],
      "probe_repeatable_in_process": true,
      "probe_seed_sensitive": true,
      "synthetic_comparisons": {
        "more_cores": {
          "verdict": "benign_differences",
          "keys": [
            "cpu_count"
          ]
        },
        "thread_env_set": {
          "verdict": "floats_may_change",
          "keys": [
            "env.OMP_NUM_THREADS"
          ]
        },
        "other_blas": {
          "verdict": "floats_may_change",
          "keys": [
            "numpy.blas"
          ]
        },
        "numpy_upgrade": {
          "verdict": "bytes_may_change",
          "keys": [
            "numpy.version"
          ]
        },
        "hash_seed_fixed": {
          "verdict": "bytes_may_change",
          "keys": [
            "env.PYTHONHASHSEED"
          ]
        }
      }
    }

## Reading the result
- `live_fingerprint_has_identifying_fields` is `false` and the 17 field names are listed: the demo prints names, not this machine's values, so the reference output is the same on every computer.
- `probe_repeatable_in_process` is `true` and `probe_seed_sensitive` is `true`: the probe is deterministic and does react to its input.
- More cores alone is `benign_differences` (`cpu_count`). A different thread-count variable or BLAS is `floats_may_change`. A different NumPy version or a fixed `PYTHONHASHSEED` is `bytes_may_change`, because those can change bytes, not just last digits.
- `python3 future-edition/reproducibility/162-environment-fingerprint/tool.py --show-live` prints this machine's own fingerprint and probe digest. Those values will differ on your machine; that is the point.

## Use it on your own predictions
    from tool import collect_fingerprint, numeric_probe, compare
    mine = collect_fingerprint(); mine["probe"] = numeric_probe(0)["digest"]
    # ship `mine` as environment.json; an auditor loads it and compares:
    result = compare(reference_fingerprint, mine)   # {"verdict": ..., "differences": [{"key", "class"}]}
The policy table `POLICY` is a plain dict; extend it for libraries you depend on.

## Limits
- The policy classes are rules of thumb, not guarantees. Equal fingerprints do not prove identical output, and different ones do not prove different output.
- The probe covers only the operations it lists. Your own kernels (sparse algebra, FFT, optimisers) can behave differently while the probe agrees.
- `numpy.show_config(mode="dicts")` needs a recent NumPy; on older versions BLAS, LAPACK and SIMD are recorded as `unknown`.
- GPU libraries, compiler flags and the C library version are not recorded.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
