# NetPulse

Finds the first cause of a network failure instead of listing every symptom.
It checks the route, router, internet, DNS and web, then suggests what to do.

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python -m uvicorn netpulse.web:app --host 127.0.0.1 --port 8001

Open http://127.0.0.1:8001 and pick a simulated failure, or test your network.

Real checks are Linux only. They ping your router and contact 1.1.1.1,
9.9.9.9 and connectivitycheck.gstatic.com. Simulations send no probes.

Created by Christian Pala with AI assistance.
