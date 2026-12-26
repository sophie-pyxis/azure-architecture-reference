"""Four cloud architectures as small programs that can be broken on purpose.

What it does: holds the rules of four reference architectures, apart from any cloud.
Who calls it: `python -m archlab` (the page), `python -m archlab.demo` (the results) and the tests.
What it returns: nothing by itself; each module says what it returns.

    ports.py <- lab_data / lab_ml / lab_web / lab_bi -> demo.py -> docs/results.json
       ^
       +-- standins.py (this process)  aws.py (S3, SQS)  azure.py (Blob, Queue Storage)
"""
