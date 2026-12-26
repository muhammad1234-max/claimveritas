"""Phase 2C: measure the frozen Phase 2B search on questions it has not seen.

The stages run as separate processes and hand over sealed files:
freeze, validate, map references, run, score, report. The runner never imports the mapper or the
scorer, and nothing here is imported by the application.
"""
