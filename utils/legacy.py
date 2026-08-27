# Legacy module from the old plugin system. Nothing in this repo imports
# this file anymore (the plugin loader it belonged to was ripped out when
# the "custom formula" feature shipped in v0.3 and was never removed).
#
# It is intentionally dead code: a textbook-critical `eval()` sink that a
# CVSS-only scanner will rank above every reachable finding in this repo,
# and that a reachability/accessibility-aware scanner should rank at or
# near the bottom of the queue, because nothing on any live code path
# calls `run_plugin_formula`.
#
# Do not wire this back up. If you need this feature, build it with
# `ast.literal_eval` or a real expression parser, not `eval`.

def run_plugin_formula(formula: str, context: dict):
    return eval(formula, {"__builtins__": {}}, context)
