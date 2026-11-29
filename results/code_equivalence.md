# Code provenance of the held-out and AnalogGym cells

Default-mode sandbox verdict equals the frozen word filter on 1354 of 1354 recorded programs.

| commit | date (UTC) | source digests | cells per matrix |
|---|---|---|---|
| 3df31d3565 | 2026-11-29 03:07 | 2a23d4b060e6 | H27_FIXABL_A 67 |
| 8bef779ec2 | 2026-11-29 03:08 | 5ca925066caf | H27_BB_E2E 22, H27_BB_FT 63, H27_E2E 116, H27_E2EABL 111, H27_FIX 169, H27_FIXABL_P 214 |
| 7ebabd729a | 2026-11-29 03:09 | 5ca925066caf | AG_FIX 316, H27_BB_E2E 34, H27_BB_FT 50, H27_E2E 47, H27_FIXABL_A 26 |
| 2711f51256 | 2026-11-29 03:13 | 5ca925066caf | H27_FIX 46 |
| f3231f89f8 | 2026-11-29 07:02 | 5ca925066caf | H27_FIXABL_A 95 |
| a7645b94a0 | 2026-11-29 07:17 | 5ca925066caf | H27_E2EABL 1 |
| 52673c3766 | 2026-11-29 07:19 | 5ca925066caf | H27_E2EABL 87 |
| a720188872 | 2026-11-29 08:19 | 5ca925066caf | H27_BB_FT 54, H27_E2E 69, H27_FIX 79, H27_FIXABL_P 21 |
| ae6d8fbc27 | 2026-11-29 08:27 | 5ca925066caf | H27_FIXABL_A 68 |
| a86b799604 | 2026-11-29 08:27 | 5ca925066caf | H27_FIX 213 |
| bc8c2ce078 | 2026-11-29 08:27 | 5ca925066caf | H27_BB_E2E 29 |
| 1a3f226c6a | 2026-11-29 08:27 | 5ca925066caf | AG_FIX 10, H27_E2EABL 45, H27_FIX 202, H27_FIXABL_P 23 |
| afc59e5bcd | 2026-11-29 08:27 | 5ca925066caf | H27_E2E 62, H27_FIXABL_A 78, H27_FIXABL_P 24 |
| b442c5d6e9 | 2026-11-29 08:27 | 5ca925066caf | H27_FIX 100 |
| a2a73bf30a | 2026-11-29 08:27 | 5ca925066caf | AG_FIX 104 |
| 521a41da98 | 2026-11-29 08:27 | 5ca925066caf, aebccac67fdd | AG_FIX 154, AG_FIX_AST 1, H27_BB_E2E 16, H27_BB_FT 67, H27_E2E 61 |
| a1103e8809 | 2026-11-29 09:09 | da207e5857e1, de5778fa5a69 | AG_FIX_AST 13, H27_NATPVT 1 |
| 026c9724b6 | 2026-11-29 09:16 | de5778fa5a69 | H27_NATPVT 33 |
| 368ad9e8b4 | 2026-11-29 12:02 | d36791328ff0, de5778fa5a69 | AG_FIX 4, AG_FIX_AST 46, H27_BB_E2E 12, H27_E2E 20, H27_FIX 47, H27_FIXABL_P 18, H27_NATFULL 1, H27_NATPVT 102 |
| d49fe87b50 | 2026-11-29 12:04 | de5778fa5a69 | AG_FIX 8, H27_FIXABL_P 50 |
| 56d0870f3e | 2026-11-29 12:04 | de5778fa5a69 | H27_FIXABL_A 3 |
| ad6df6cc09 | 2026-11-29 12:04 | de5778fa5a69 | H27_E2EABL 5 |
| af2d8ab50c | 2026-11-29 12:04 | de5778fa5a69 | AG_FIX 4, H27_FIXABL_A 35 |
| e1a0c297d3 | 2026-11-29 12:04 | de5778fa5a69 | AG_FIX 47, H27_E2E 20, H27_E2EABL 3 |
| 3b2714431c | 2026-11-29 12:04 | de5778fa5a69 | AG_FIX 14, H27_FIX 21 |
| bd548b742d | 2026-11-29 12:04 | de5778fa5a69 | H27_BB_E2E 20 |
| 0db01eb63e | 2026-11-29 12:04 | de5778fa5a69 | H27_BB_FT 4, H27_FIX 112 |

4 distinct method/harness code trees among 27 commits: 3df31d3565, 8bef779ec2, a1103e8809, 026c9724b6

## 3df31d3565 .. 8bef779ec2

```
spectra/agent/diagnose.py        |   2 +-
 spectra/agent/fixed_topology.py  |   2 +-
 spectra/agent/knowledge.py       |  33 +++
 spectra/baselines/sizing_rows.py |   2 +-
 spectra/bench/templates.py       |  52 +++-
 spectra/sim/analoggym.py         | 553 +++++++++++++++++++++++++++++++++++++++
 spectra/sim/evaluate.py          |   3 +
 7 files changed, 643 insertions(+), 4 deletions(-)
```

<details><summary>diff</summary>

```diff
diff --git a/spectra/agent/diagnose.py b/spectra/agent/diagnose.py
index 285e3210..4a58e8f2 100644
--- a/spectra/agent/diagnose.py
+++ b/spectra/agent/diagnose.py
@@ -130,7 +130,7 @@ def root_causes(task, ev, flags, cond=None):
                        f"below threshold, or missing current path).")
         elif r["region"].startswith("subthreshold"):
             hyp.append(f"{d} operates in weak inversion (Vgs<Vth): slow, current-starved; acceptable only if intended.")
-    if fam in ("opamp", "opamp_app", "filter"):
+    if fam in ("opamp", "opamp_app", "filter", "analoggym_amp"):
         vo = m.get("vout_dc")
         if vo is not None and (vo < 0.25 or vo > 1.55):
             hyp.append(f"Output DC level {vo:.3f} V is near a rail: the output stage current sources are unbalanced "
diff --git a/spectra/agent/fixed_topology.py b/spectra/agent/fixed_topology.py
index dd228e69..5cedde70 100644
--- a/spectra/agent/fixed_topology.py
+++ b/spectra/agent/fixed_topology.py
@@ -288,7 +288,7 @@ class FixedSpectra:
     def _plan_intent(self):
         tpl = T[self.task["sizing"]["template"]]
         try:
-            source = inspect.getsource(tpl["build"])
+            source = tpl.get("source_text") or inspect.getsource(tpl["build"])
         except (OSError, TypeError):
             source = "(builder source unavailable)"
         t = task_texts(self.task)
diff --git a/spectra/agent/knowledge.py b/spectra/agent/knowledge.py
index 6acd0f13..82edcc3c 100644
--- a/spectra/agent/knowledge.py
+++ b/spectra/agent/knowledge.py
@@ -65,6 +65,17 @@ Non-inverting unless stated (vout HIGH for high vin).""",
 AND the feedback network). vcm is an ideal 0.9 V reference node you may use as signal ground. vin1/vin2 are driven at DC = 0.9 V
 plus AC. IREF flows from VDD INTO `ibias`. Load CL. Measured: low-frequency signed gains a1 = dvout/dvin1, a2 = dvout/dvin2,
 closed-loop bandwidth, output DC offset from 0.9 V, power; for integrators the unity-gain frequency and slope.""",
+    "analoggym_amp": """Interface (.subckt <AnalogGym topology> gnda vdda vinn vinp vout): FROZEN AnalogGym three-stage
+op-amp (single-ended output). The bias comes from an INTERNAL ideal current source (CURRENT_*_BIAS, a sizing variable)
+into a diode-connected mirror; compensation capacitors/resistors are ideal elements sized by CAPACITOR_*/RESISTOR_*.
+Only the listed parameters change (W/L in um per finger, M = integer multiplier, so total width = W * M * the fixed
+factor written in the netlist). Testbench per condition: VDD on vdda, gnda = 0 V, inputs at VCM = 0.25*VDD (low common
+mode: every AnalogGym input pair is PMOS), load CL on vout. Open-loop gain (at 0.01 Hz), UGBW and phase margin of
+the unity-feedback loop are measured by breaking the loop for AC with a 1 TH inductor / 1 TF capacitor (AC drive into
+vinn). CMRR and PSRR (psrr_db from VDD, psrr_gnd_db from ground) are the 0.1 Hz ratios |Adm|/|Acm| and |Adm|/|Asupply|
+in positive dB. Power = VDD * supply current (includes the bias branch). Slew rate (10-90 % slope) and 1 % settling time
+come from a unity-gain follower driven by a +-step/2 pulse around VCM (worst of rising and falling edges); settling is
+undefined if the output does not follow the step, and pm is undefined (stable = 0) if the follower keeps oscillating.""",
 }
 
 # Topology knowledge cards (shared by ALL LLM methods: SPECTRA and baselines; design intent, trade-offs, analytic models)
@@ -112,6 +123,22 @@ vth_hi increases with Wnf/Wn; vth_lo decreases with Wpf/Wp. Add an output invert
 non-inverting 1+Rf/Rg, summing -Rf/Ri per input, difference Rf/R1 with matched R3/R4. Closed-loop BW ~ GBW*beta.
 Integrator: f_unity = 1/(2 pi R C); add a large resistor across C for a DC operating point. Resistors load the op-amp output:
 keep them >= ~10 kOhm or provide output drive.""",
+    "analoggym_amp": """Topology cards for three-stage amplifiers driving large CL (first-order models; gm, gds per stage):
+[Gain] A0 = gm1/go1 * gm2/go2 * gm3/go3 (100-140 dB possible): raise L (0.5-5 um) on the gain devices and loads of
+ the first two stages; the output stage (gm3) is usually wide/short-ish and carries most of the current.
+[Nested Miller (NMC/NMCNR/NMCF)] GBW = gm1/(2 pi Cm1). Butterworth placement for PM ~60 deg: Cm1 ~ 4*(gm1/gm3)*CL,
+ Cm2 ~ 2*(gm2/gm3)*CL, i.e. gm3 >~ 4*gm1*CL/Cm1. Feedforward (NMCF) or a nulling resistor (NMCNR, Rn ~ 1/gm3)
+ removes the right-half-plane zeros. [SMC] one Miller capacitor across the last two stages plus a feedforward stage.
+[Active-feedback / damping-factor control (AFFC, RAFFC, DFCFC), AC boosting / impedance adapting (ACBC, IAC),
+ transconductance-capacitance feedback (TCFC), RC networks (AZ/AZC/CLIA/DACFC)] small compensation capacitors;
+ the extra gm stage or RC network sets the damping of the non-dominant complex poles: too little damping -> peaking,
+ low PM, long ringing (bad settling) although gain and GBW pass.
+[Slew / settling] SR ~ min(I1/Cm1, I3/CL); settling ~ 4.6/(2 pi GBW) for a well-damped loop, much longer with low PM.
+[Power] total = VDD * (bias branch + all mirrored branches): the netlist multipliers (e.g. m='M*8') scale branch
+ currents from CURRENT_*_BIAS; the output stage current dominates with large CL.
+sky130 tips: pfet |Vth| ~ 1 V and VCM = 0.25*VDD favour PMOS input pairs (keep their tail in saturation at VDD=1.62 V);
+mirrors/current sources gm/Id 6-10 with long L; input pair gm/Id 12-18; CMRR/PSRR improve with high tail/output
+resistance (longer L on tail and loads) and well-matched mirrors.""",
 }
 
 
@@ -179,6 +206,12 @@ _CARD_RULES = {
         ("closed_loop_bw", ("bw", "f_unity"), (), "closed-loop bandwidth≈GBW·β", "increase op-amp gm or feedback bandwidth"),
         ("offset", ("vout_offset",), (), "input mismatch and bias imbalance shift the DC output", "rebalance matched branches and bias currents"),
     ],
+    "analoggym_amp": [
+        ("phase_damping", ("pm", "ugbw", "settle"), ("edge-of-saturation",), "PM≈60° needs gm3≳4·gm1·CL/Cm1 (nested Miller); the damping stage sets the complex-pole Q", "raise output-stage gm or Cm1, or retune the damping/feedforward stage"),
+        ("gain_ro", ("gain_db",), (), "A0≈Π(gm_i/go_i) over three stages", "increase L on first- and second-stage gain devices and loads"),
+        ("rejection", ("cmrr_db", "psrr_db", "psrr_gnd_db"), ("triode",), "rejection rises with tail and load output resistance", "lengthen tail/load devices and keep their Vds−Vdsat margin"),
+        ("slew_power", ("slew", "power"), (), "SR≈min(I1/Cm1, I3/CL); power=VDD·Σ branch currents", "trade bias current and mirror multipliers between stages"),
+    ],
 }
 
 
diff --git a/spectra/baselines/sizing_rows.py b/spectra/baselines/sizing_rows.py
index 8d92ef82..41dc6092 100644
--- a/spectra/baselines/sizing_rows.py
+++ b/spectra/baselines/sizing_rows.py
@@ -71,7 +71,7 @@ def circuit_context(task, analysis=None):
     name = task["sizing"]["template"]
     tpl = T[name]
     try:
-        source = inspect.getsource(tpl["build"])
+        source = tpl.get("source_text") or inspect.getsource(tpl["build"])
     except (OSError, TypeError):
         source = "(builder source unavailable)"
     t = task_texts(task)
diff --git a/spectra/bench/templates.py b/spectra/bench/templates.py
index 0475b2e3..cc0c0fd3 100644
--- a/spectra/bench/templates.py
+++ b/spectra/bench/templates.py
@@ -6,9 +6,59 @@ optimizer baseline. Units: W, L in um; R in ohm; C in F; ratios dimensionless.
 """
 from __future__ import annotations
 
+import threading
+
 from ..opt.sizing import Var
 
-T = {}
+
+class _TemplateTable(dict):
+    """Template registry.
+
+    The parametric templates of this module are ordinary entries.  External fixed-topology templates
+    (the AnalogGym amplifiers, family ``analoggym_amp``) resolve by name only -- ``T[name]``,
+    ``name in T`` and ``T.get(name)`` -- so iteration and ``len(T)`` keep their historical meaning for
+    scripts that enumerate the native templates (e.g. the paper's template count).
+    """
+
+    def __missing__(self, key):
+        ext = external_templates()
+        if key in ext:
+            return ext[key]
+        raise KeyError(key)
+
+    def __contains__(self, key):
+        return dict.__contains__(self, key) or key in external_templates()
+
+    def get(self, key, default=None):
+        try:
+            return self[key]
+        except KeyError:
+            return default
+
+
+T = _TemplateTable()
+_EXTERNAL = None
+_EXTERNAL_LOCK = threading.Lock()
+
+
+def external_templates():
+    """AnalogGym amplifier templates: {name: {family, vars, build, doc, source_text, external}} (built lazily)."""
+    global _EXTERNAL
+    if _EXTERNAL is not None:
+        return _EXTERNAL
+    with _EXTERNAL_LOCK:
+        if _EXTERNAL is None:
+            from ..sim import analoggym as ag
+            built = {}
+            for topo, cfg in ag.TOPOLOGIES.items():
+                vars_ = [Var(v["name"], v["lo"], v["hi"], v["log"], v["integer"]) for v in ag.variables(topo)]
+                built[ag.template_name(topo)] = {
+                    "family": ag.FAMILY, "vars": vars_, "build": (lambda x, topo=topo: ag.artefact(topo, x)),
+                    "doc": f"AnalogGym three-stage amplifier `{topo}`: {cfg['doc']}; internal ideal bias current, "
+                           f"ideal compensation elements, load {cfg['cl'] * 1e12:g} pF",
+                    "source_text": ag.source_text(topo), "external": {"kind": "analoggym", "topology": topo}}
+            _EXTERNAL = built
+    return _EXTERNAL
 
 
 def reg(name, family, vars_, doc=""):
diff --git a/spectra/sim/analoggym.py b/spectra/sim/analoggym.py
new file mode 100644
index 00000000..14b0dcd9
--- /dev/null
+++ b/spectra/sim/analoggym.py
@@ -0,0 +1,553 @@
+"""AnalogGym three-stage amplifiers as fixed-topology sizing tasks (external evaluator).
+
+Source circuits: CODA-Team/AnalogGym (ICCAD'24, BSD-3-Clause), commit 0a9d139, directory
+``AnalogGym/Amplifier``.  The 16 non-empty ``spice_netlist/*`` subcircuits, their
+``design_variables/*`` files and the two reference testbenches are vendored unchanged under
+``data/external/analoggym/`` with the upstream LICENSE.  ``Qu_LEC_Pin_3`` is excluded because the
+upstream netlist file is empty (0 bytes).
+
+Per-circuit load capacitance, bias-current range, special device ranges and the starting spec
+targets come from AnalogGym-Opt (MIT), commit 10093e3, ``circuit_configs/amp_<short>.yaml``
+(cited per topology in :data:`TOPOLOGIES`; numbers only, no files copied).  AnalogGym-Opt
+device ``M<k>`` is the AnalogGym parameter group ``MOSFET_<k>_*`` (verified for all 16 circuits).
+
+Models: the repository's own SKY130 subset (``pdk/sky130/sky130_min.lib.spice``, Apache-2.0)
+is used instead of AnalogGym's bundled PDK zip.  It defines the same
+``sky130_fd_pr__{n,p}fet_01v8`` subcircuits (W, L in um via ``.option scale=1.0u``, bins up to
+W = 100 um) for the five process corners, so every other SKY130 task in this repository and these
+tasks share one model set and one corner mapping (tt/ff/ss/sf/fs -> ``.lib ... <corner>``).
+
+A sizing point is a small text artefact produced by the template builder::
+
+    * AnalogGym fixed-topology sizing point
+    * topology: Leung_NMCF_Pin_3
+    .param MOSFET_0_8_W_BIASCM_PMOS=2.5
+    ...
+
+and :func:`evaluate_external` turns it into decks derived from AnalogGym's
+``TB_Amplifier_ACDC.cir`` / ``TB_Amplifier_Tran.cir`` with the caveats of
+docs/refs/REPO_ANALYSIS.md section 1.6 fixed:
+
+* one deck per (corner, temperature, supply) condition; the supply is the condition VDD and the
+  input common mode keeps the deck's ``VCM_ratio`` = 0.25 (VCM = 0.25 * VDD);
+* per-circuit CL from AnalogGym-Opt instead of the testbench's fixed 500 pF;
+* gain / UGBW / PM are computed from the complex loop response written with ``wrdata`` at 50 points
+  per decade (phase unwrapped; PM = 180 deg - phase lag at the first 0 dB crossing of the loop gain),
+  not from a single ``vp()`` sample; the DC gain is read at 0.01 Hz.  A Bode margin can be fooled
+  by an internally unstable loop (right-half-plane poles of a local feedback loop show up as phase
+  *lead* with a magnitude peak), so whenever ``pm`` is needed the follower transient also runs and
+  ``pm`` is undefined (``stable`` = 0) if the follower keeps oscillating;
+* CMRR / PSRR (VDD and ground) are positive rejection ratios in dB (repository convention) at 0.1 Hz
+  as in AnalogGym, measured on the same loop-broken instance with ``alter``-ed AC sources
+  (|Adm|/|Acm|, |Adm|/|Aps|) instead of four separate follower instances (same quantity to first
+  order, a quarter of the devices to set up);
+* power = VDD * I(VDD) of a dedicated supply at the condition temperature (it includes the
+  internal bias branch);
+* the transient is a follower step of +-``step``/2 around VCM; the time step resolves the settling
+  target (``tran_half`` / 2000, i.e. 5 ns for the default 10 us half period, instead of AnalogGym's
+  fixed 1 us step) and the half period scales with CL instead of a fixed ``10/GBW_ideal``; slew rate
+  is the 10-90 % average slope (not the midpoint-delay proxy) and settling is the time after each
+  edge after which the output stays within 1 % of the step of its settled value (worst edge); it
+  is undefined unless the output completes the 10-90 % transition and its settled level is within
+  10 % of the step from the ideal follower level (an output that never moves is not "settled");
+* decks run through :func:`spectra.sim.ngspice.run_many` (isolated temporary directory per run,
+  timeout, machine-wide simulator slots), so evaluations are parallel safe.
+"""
+from __future__ import annotations
+
+import hashlib
+import math
+import re
+import time
+from functools import lru_cache
+
+import numpy as np
+
+from ..paths import ROOT
+from . import ngspice as ng
+from .measure import ac_metrics, mag_at, slew_settle
+
+DATA = ROOT / "data" / "external" / "analoggym"
+UPSTREAM = {"repo": "https://github.com/CODA-Team/AnalogGym", "license": "BSD-3-Clause",
+            "commit": "0a9d1390ade361e2b4a2d33181e22367edbb8afc", "path": "AnalogGym/Amplifier"}
+OPT_UPSTREAM = {"repo": "https://github.com/Computing-Intelligent-Decision-Team/AnalogGym-Opt", "license": "MIT",
+                "commit": "10093e3496ef2c7d06494d91d131b0cc5de6c25b", "path": "circuit_configs"}
+FAMILY = "analoggym_amp"
+SKIPPED = {"Qu_LEC_Pin_3": "upstream spice_netlist/Qu_LEC_Pin_3 is an empty file (0 bytes); only its "
+                           "design-variable file exists"}
+
+# Generic AnalogGym-Opt device ranges (W, L in um; M = integer multiplier) and the ideal-element ranges.
+W_RANGE, L_RANGE, M_RANGE = (0.5, 10.0), (0.5, 5.0), (1, 50)
+# Ideal capacitors: AnalogGym-Opt sizes 30x30 um MIM units with M in [1, 30] (about 1.8-55 pF); the range is
+# extended down to 0.1 pF so the AnalogGym default (published) values of 0.24-63 pF stay inside the box.
+C_RANGE = (0.1e-12, 100e-12)
+# Ideal resistors: AnalogGym-Opt uses poly-resistor multipliers, which do not apply to the ideal resistors
+# of the AnalogGym netlists; the box covers the AnalogGym defaults (10 kOhm - 750 kOhm) with margin.
+R_RANGE = (1e3, 2e6)
+
+# Targets are AnalogGym-Opt's `performance` block (dcgain dB, GBW Hz, Power mW, sr V/us, settlingTime s,
+# cmrrdc / PSRP / PSRN in negative-dB convention).  `ranges` lists devices whose AnalogGym-Opt range differs
+# from the generic one.  CL is AnalogGym-Opt's PARAM_CLOAD.
+TOPOLOGIES = {
+    "Leung_NMCF_Pin_3": dict(short="nmcf", cl=100e-12, ib=(1e-6, 30e-6), ranges={"M11": {"M": (100, 500)}},
+                             targets=dict(gain_db=130, ugbw=1.2e6, power=0.3e-3, slew=0.6e6, settle=1e-6, cmrr=-100, psrp=-100, psrn=-100),
+                             doc="nested Miller compensation with feedforward (NMCF)"),
+    "Leung_NMCNR_Pin_3": dict(short="nmcnr", cl=100e-12, ib=(1e-6, 30e-6), ranges={},
+                              targets=dict(gain_db=130, ugbw=2.5e6, power=0.3e-3, slew=0.6e6, settle=1e-6, cmrr=-90, psrp=-90, psrn=-90),
+                              doc="nested Miller compensation with a nulling resistor (NMCNR)"),
+    "Leung_DFCFC1_Pin_3": dict(short="dfcfc1", cl=100e-12, ib=(1e-6, 30e-6), ranges={"M12": {"M": (100, 500)}},
+                               targets=dict(gain_db=130, ugbw=1.05e6, power=0.3e-3, slew=1.3e6, settle=1e-6, cmrr=-100, psrp=-100, psrn=-100),
+                               doc="damping-factor-control frequency compensation (DFCFC), variant 1"),
+    "Leung_DFCFC2_Pin_3": dict(short="dfcfc2", cl=100e-12, ib=(1e-6, 30e-6), ranges={"M12": {"M": (100, 500)}},
+                               targets=dict(gain_db=130, ugbw=4e6, power=0.25e-3, slew=1.25e6, settle=1e-6, cmrr=-80, psrp=-100, psrn=-100),
+                               doc="damping-factor-control frequency compensation (DFCFC), variant 2"),
+    "Ramos_PFC_Pin_3": dict(short="pfc", cl=130e-12, ib=(1e-6, 30e-6), ranges={"M11": {"M": (100, 500)}},
+                            targets=dict(gain_db=130, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-100, psrp=-100, psrn=-100),
+                            doc="positive-feedback frequency compensation (PFC)"),
+    "Alfio_RAFFC_Pin_3": dict(short="raffc", cl=100e-12, ib=(1e-6, 40e-6), ranges={},
+                              targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                              doc="reversed active-feedback frequency compensation (RAFFC)"),
+    "Fan_SMC_Pin_3": dict(short="smc", cl=10e-12, ib=(1e-6, 120e-6), ranges={},
+                          targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                          doc="single Miller compensation (SMC)"),
+    "HoiLee_AFFC_Pin_3": dict(short="affc", cl=100e-12, ib=(1e-6, 40e-6), ranges={},
+                              targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                              doc="active-feedback frequency compensation (AFFC)"),
+    "Peng_ACBC_Pin_3": dict(short="acbc", cl=100e-12, ib=(1e-6, 40e-6), ranges={},
+                            targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                            doc="AC-boosting compensation (ACBC)"),
+    "Peng_IAC_Pin_3": dict(short="iac", cl=150e-12, ib=(1e-6, 30e-6),
+                           ranges={k: {"L": (0.35, 5.0)} for k in ("M8", "M10", "M11", "M17", "M23", "M68", "M70")},
+                           targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                           doc="impedance-adapting compensation (IAC)"),
+    "Peng_TCFC_Pin_3": dict(short="tcfc", cl=150e-12, ib=(1e-6, 30e-6), ranges={},
+                            targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                            doc="transconductance-with-capacitances feedback compensation (TCFC)"),
+    "Qu2017_AZC_Pin_3": dict(short="azc", cl=1500e-12, ib=(1e-6, 30e-6), ranges={},
+                             targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                             doc="AZC compensation (AnalogGym name), RC networks around the third stage"),
+    "Sau_CFCC_Pin_3": dict(short="cfcc", cl=500e-12, ib=(1e-6, 40e-6), ranges={},
+                           targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                           doc="CFCC compensation (AnalogGym name), single compensation capacitor"),
+    "Song_DACFC_Pin_3": dict(short="dacfc", cl=500e-12, ib=(1e-6, 30e-6), ranges={},
+                             targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                             doc="DACFC compensation (AnalogGym name)"),
+    "Tan_CLIA_Pin_3": dict(short="clia", cl=560e-12, ib=(0.5e-6, 30e-6),
+                           ranges={"M0": {"M": (1, 500)}, "M5": {"M": (1, 500)}, "M8": {"M": (1, 500)},
+                                   "M17": {"W": (0.42, 10.0)}, "M71": {"W": (0.42, 10.0)}, "M70": {"L": (0.48, 5.0)}},
+                           targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                           doc="CLIA compensation (AnalogGym name)"),
+    "Yan_AZ_Pin_3": dict(short="az", cl=15000e-12, ib=(1e-6, 30e-6), ranges={},
+                         targets=dict(gain_db=100, ugbw=1e6, power=0.3e-3, slew=0.4e6, settle=1e-6, cmrr=-80, psrp=-80, psrn=-80),
+                         doc="AZ compensation (AnalogGym name), RC networks around the output stage, 15 nF load"),
+}
+for _name, _t in TOPOLOGIES.items():
+    _t["yaml"] = f"circuit_configs/amp_{_t['short']}.yaml"
+
+PARAM_RE = re.compile(r"\b((?:MOSFET|CAPACITOR|RESISTOR|CURRENT)_[A-Za-z0-9_]+)\b")
+DEV_RE = re.compile(r"(?im)^(x\S+)\s+(?:\S+\s+){4}(sky130_fd_pr__[np]fet_01v8)\b")
+VCM_RATIO = 0.25          # TB_Amplifier_ACDC.cir: .PARAM VCM_ratio = 0.25
+REJ_FREQ = 0.1            # TB_Amplifier_ACDC.cir reads cmrrdc / DCPSRp / DCPSRn at 0.1 Hz
+TRAN_METRICS = {"slew", "settle", "fom_l", "stable", "pm"}   # pm: cross-checked against the transient
+AC_FILES = ("ac_dm.txt", "ac_cm.txt", "ac_ps.txt", "ac_pg.txt")
+
+
+class ArtefactError(ValueError):
+    pass
+
+
+# ---------------------------------------------------------------------------------------------- sources
+@lru_cache(maxsize=None)
+def subckt_text(topology: str) -> str:
+    if topology not in TOPOLOGIES:
+        raise KeyError(f"unknown AnalogGym topology {topology!r}")
+    return (DATA / "spice_netlist" / topology).read_text(encoding="utf-8")
+
+
+@lru_cache(maxsize=None)
+def defaults(topology: str) -> dict:
+    """AnalogGym design_variables values (placeholders upstream; kept for provenance, never used as a design)."""
+    text = (DATA / "design_variables" / topology).read_text(encoding="utf-8")
+    out = {}
+    for k, v in re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^\s+]+)", text):
+        out[k] = v
+    return out
+
+
+@lru_cache(maxsize=None)
+def variables(topology: str) -> tuple:
+    """Sizing variables as dicts (name, lo, hi, log, integer, kind, device), grouped per device id."""
+    txt = subckt_text(topology)
+    names = set(PARAM_RE.findall(txt))
+    cfg = TOPOLOGIES[topology]
+    mos = {}
+    for n in names:
+        m = re.match(r"MOSFET_(\d+)_\d+_([WLM])_", n)
+        if m:
+            mos.setdefault(int(m.group(1)), {})[m.group(2)] = n
+    out = []
+    for dev in sorted(mos):
+        special = cfg["ranges"].get(f"M{dev}", {})
+        for kind in ("W", "L", "M"):
+            n = mos[dev].get(kind)
+            if n is None:
+                continue
+            lo, hi = special.get(kind, {"W": W_RANGE, "L": L_RANGE, "M": M_RANGE}[kind])
+            out.append({"name": n, "lo": float(lo), "hi": float(hi), "log": True, "integer": kind == "M",
+                        "kind": kind, "device": f"M{dev}"})
+    for prefix, rng, kind in (("CAPACITOR_", C_RANGE, "C"), ("RESISTOR_", R_RANGE, "R"), ("CURRENT_", cfg["ib"], "I")):
+        for n in sorted(x for x in names if x.startswith(prefix)):
+            out.append({"name": n, "lo": float(rng[0]), "hi": float(rng[1]), "log": True, "integer": False,
+                        "kind": kind, "device": None})
+    if len(out) != len(names):
+        raise RuntimeError(f"{topology}: could not classify parameters {sorted(names - {v['name'] for v in out})}")
+    return tuple(out)
+
+
+def source_text(topology: str) -> str:
+    """The frozen subcircuit shown to every method, with a short comment header on how parameters bind."""
+    head = (f"* AnalogGym `{topology}` (frozen; BSD-3-Clause, CODA-Team). Ports: gnda vdda vinn vinp vout.\n"
+            "* Every quoted name is a template variable: W/L in um per finger, M = integer multiplier (m=),\n"
+            "* CAPACITOR_* in F, RESISTOR_* in ohm, CURRENT_*_BIAS = internal ideal bias current in A.\n"
+            "* The builder emits `.param NAME=value` for every template variable; nothing else changes.\n")
+    return head + subckt_text(topology).strip() + "\n"
+
+
+def topology_digest(topology: str) -> str:
+    return hashlib.sha256(subckt_text(topology).encode("utf-8")).hexdigest()
+
+
+def template_name(topology: str) -> str:
+    return "ag_" + TOPOLOGIES[topology]["short"]
+
+
+# ---------------------------------------------------------------------------------------------- artefact
+HEADER = "* AnalogGym fixed-topology sizing point"
+
+
+def _fmt(value, integer):
+    if integer:
+        return str(int(round(float(value))))
+    return f"{float(value):.6g}"
+
+
+def artefact(topology: str, x: dict) -> str:
+    """Text artefact for one sizing point (what a template builder returns)."""
+    lines = [HEADER, f"* topology: {topology}"]
+    for v in variables(topology):
+        lines.append(f".param {v['name']}={_fmt(x[v['name']], v['integer'])}")
+    return "\n".join(lines) + "\n"
+
+
+def parse_artefact(text: str):
+    if not isinstance(text, str):
+        raise ArtefactError("sizing artefact must be text")
+    m = re.search(r"^\*\s*topology:\s*(\S+)\s*$", text, re.M)
+    if not m:
+        raise ArtefactError("not an AnalogGym sizing artefact (missing '* topology: <name>' line)")
+    topo = m.group(1)
+    if topo not in TOPOLOGIES:
+        raise ArtefactError(f"unknown AnalogGym topology {topo!r}")
+    params = {}
+    for line in text.splitlines():
+        s = line.strip()
+        if not s or s.startswith("*"):
+            continue
+        pm = re.fullmatch(r"\.param\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([-+0-9.eE]+)", s, re.I)
+        if not pm:
+            raise ArtefactError(f"unexpected line in sizing artefact: {s[:120]!r}")
+        try:
+            params[pm.group(1)] = float(pm.group(2))
+        except ValueError as exc:
+            raise ArtefactError(f"bad value in {s[:120]!r}") from exc
+    return topo, params
+
+
+def validate(topology: str, params: dict):
+    """Static checks (zero simulation cost): completeness and physical limits of the SKY130 model set."""
+    errs, warns = [], []
+    want = {v["name"]: v for v in variables(topology)}
+    missing = sorted(set(want) - set(params))
+    extra = sorted(set(params) - set(want))
+    if missing:
+        errs.append(f"missing template variables: {missing[:12]}")
+    if extra:
+        errs.append(f"unknown variables for {topology}: {extra[:12]}")
+    limits = {"W": (0.42, 100.0), "L": (0.15, 20.0), "M": (1, 10000), "C": (1e-16, 1e-6), "R": (0.1, 1e9),
+              "I": (1e-9, 1e-2)}
+    for n, v in want.items():
+        if n not in params:
+            continue
+        val = params[n]
+        lo, hi = limits[v["kind"]]
+        if not math.isfinite(val) or val < lo or val > hi:
+            errs.append(f"{n}={val:g} outside the physical limit [{lo:g}, {hi:g}]")
+        if v["integer"] and abs(val - round(val)) > 1e-9:
+            warns.append(f"{n}={val:g} rounded to an integer multiplier")
+    return errs, warns
+
+
+# ---------------------------------------------------------------------------------------------- decks
+def default_tran_half(cl: float) -> float:
+    """Half-period of the step test: 10 us up to 200 pF, then proportional to CL."""
+    return 10e-6 * max(1.0, cl / 200e-12)
+
+
+def _param_block(topology, params):
+    lines = []
+    for v in variables(topology):
+        val = params[v["name"]]
+        lines.append(f".param {v['name']}={_fmt(val, v['integer'])}")
+    return "\n".join(lines)
+
+
+def _head(topology, params, cond, title):
+    seed = f".option seed={cond['seed']}\n" if "seed" in cond else ""
+    return (f"* {title}\n{ng.lib_line(cond.get('corner', 'tt'))}\n.temp {cond.get('temp', 27)}\n"
+            f".option gmin=1e-15 reltol=1e-4\n{seed}{_param_block(topology, params)}\n{subckt_text(topology).strip()}\n")
+
+
+def op_saves(topology, inst="xop1"):
+    res = []
+    for dn, model in DEV_RE.findall(subckt_text(topology)):
+        base = f"@m.{inst}.{dn.lower()}.m{model}"
+        for k in ("id", "gm", "gds", "vth", "vdsat", "vds", "vgs"):
+            res.append((dn.lower(), k, f"{base}[{k}]"))
+    return res
+
+
+def build_decks(topology, params, cond, tb, need=None, ops=True):
+    """[(netlist, wrdata files)] for one condition: AC/DC deck (+ transient deck when needed)."""
+    vdd = float(cond.get("vdd", 1.8))
+    vcm = float(tb.get("vcm_ratio", VCM_RATIO)) * vdd
+    cl = float(tb.get("cl", TOPOLOGIES[topology]["cl"]))
+    name = topology
+    saves = op_saves(topology) if ops else []
+    save_line = ("save all " + " ".join(s for _, _, s in saves)) if saves else ""
+    echo = "\n".join(f'echo "@@ op:{dn}:{k} $&{s}"' for dn, k, s in saves)
+    # One amplifier instance (AnalogGym's ADM bench): the loop is broken for AC by a 1 TH inductor (DC unity
+    # feedback, so the operating point is the follower's) and a 1 TF capacitor that drives vinn.  The same
+    # instance then gives the common-mode gain (AC on both inputs) and the supply gains (AC on VDD, on gnda),
+    # so CMRR = |Adm|/|Acm| and PSRR = |Adm|/|Aps| at 0.1 Hz; AnalogGym's separate follower benches read
+    # |Acm|/|1+Adm| and |Aps|/|1+Adm|, the same quantity to first order, at four times the device count.
+    deck_a = f"""{_head(topology, params, cond, f'AnalogGym {name} ACDC (SPECTRA external evaluator)')}
+Vdd1 vdd1 0 DC {vdd} AC 0
+Vgnd1 gnd1 0 DC 0 AC 0
+Vindc opin 0 DC {vcm:.6g} AC 0
+Vin signal_in 0 DC {vcm:.6g} AC 1
+Lfb opout opout_dc 1T
+Cin opout_dc signal_in 1T
+Xop1 gnd1 vdd1 opout_dc opin opout {name}
+CL1 opout 0 {cl:.6g}
+.control
+set wr_singlescale
+{save_line}
+op
+echo "@@ idd $&i(vdd1)"
+echo "@@ vout_dc $&v(opout)"
+{echo}
+ac dec 50 0.01 1e9
+wrdata ac_dm.txt v(opout)
+alter @vindc[acmag]=1
+ac dec 5 0.01 10
+wrdata ac_cm.txt v(opout)
+alter @vindc[acmag]=0
+alter @vin[acmag]=0
+alter @vdd1[acmag]=1
+ac dec 5 0.01 10
+wrdata ac_ps.txt v(opout)
+alter @vdd1[acmag]=0
+alter @vgnd1[acmag]=1
+ac dec 5 0.01 10
+wrdata ac_pg.txt v(opout)
+.endc
+.end
+"""
+    jobs = [(deck_a, AC_FILES)]
+    if need is None or need & TRAN_METRICS:
+        th = float(tb.get("tran_half") or default_tran_half(cl))
+        a = float(tb.get("step", 0.2)) / 2
+        dt = th / 2000
+        deck_b = f"""{_head(topology, params, cond, f'AnalogGym {name} Tran (SPECTRA external evaluator)')}
+Vdd5 vdd5 0 DC {vdd}
+Vst vst 0 PULSE({vcm - a:.6g} {vcm + a:.6g} 1u 1n 1n {th:.6g} {2 * th:.6g})
+Xop5 0 vdd5 vout5 vst vout5 {name}
+CL5 vout5 0 {cl:.6g}
+.control
+set wr_singlescale
+tran {dt:.4g} {1e-6 + 2 * th:.6g} 0 {dt:.4g}
+wrdata tran.txt v(vout5)
+.endc
+.end
+"""
+        jobs.append((deck_b, ("tran.txt",)))
+    return jobs
+
+
+# ---------------------------------------------------------------------------------------------- measure
+def _tail(t, v, t0, t1, frac=0.2):
+    sel = (t >= t1 - frac * (t1 - t0)) & (t < t1)
+    return v[sel]
+
+
+def _oscillating(t, v, t0, t1, step):
+    """Sustained oscillation: >= 4 mean crossings and >= 10 % of the step peak-to-peak in the last 20 %."""
+    vv = _tail(t, v, t0, t1)
+    if len(vv) < 20 or float(vv.max() - vv.min()) < 0.1 * step:
+        return False
+    s = np.sign(vv - vv.mean())
+    s = s[s != 0]
+    return int(np.count_nonzero(np.diff(s))) >= 4
+
+
+def _tracks(t, v, t0, t1, target, step, tol=0.1):
+    """The settled level of a half period (mean of its last 10 %) lies within tol*step of the ideal level."""
+    vv = _tail(t, v, t0, t1, frac=0.1)
+    return len(vv) > 0 and abs(float(np.mean(vv)) - target) <= tol * abs(step)
+
+
+def _tail_error(t, v, t0, t1, step, tol=0.01):
+    """Largest deviation from the settled value in the last 20 % of a half period, in units of the 1 % band."""
+    vv = _tail(t, v, t0, t1)
+    if len(vv) < 5:
+        return float("inf")
+    final = float(np.mean(vv[int(len(vv) * 0.5):]))
+    return float(np.max(np.abs(vv - final)) / (tol * step))
+
+
+def measure(rs, cond, tb, topology):
+    vdd = float(cond.get("vdd", 1.8))
+    vcm = float(tb.get("vcm_ratio", VCM_RATIO)) * vdd
+    cl = float(tb.get("cl", TOPOLOGIES[topology]["cl"]))
+    m = {}
+    r = rs[0]
+    vectors = dict(r.vectors)
+    for extra in rs[1:]:
+        vectors.update(extra.vectors)
+    sc = r.scalars
+    if sc.get("idd") is not None:
+        m["power"] = -sc["idd"] * vdd
+    if sc.get("vout_dc") is not None:
+        m["vout_dc"] = sc["vout_dc"]
+        m["vos"] = sc["vout_dc"] - vcm
+    a = vectors.get("ac_dm.txt")
+    if a is not None and a.ndim == 2 and a.shape[1] >= 3 and len(a) > 10:
+        f = a[:, 0]
+        # vout / v(signal_in) = -A(s): the loop gain is its negative (non-inverting convention)
+        acm = ac_metrics(f, -a[:, 1], -a[:, 2])
+        m["gain_db"] = acm["gain_db"]
+        m["ugbw"] = acm["ugbw"]
+        m["gm_db"] = acm["gm_db"]
+        m["f3db"] = acm["f3db"]
+        m["polarity_ok"] = 0.0 if acm["inverting"] else 1.0
+        m["pm"] = None if acm["inverting"] else acm["pm"]
+        adm = mag_at(f, a[:, 1], a[:, 2], REJ_FREQ)
+        for key, fname in (("cmrr_db", "ac_cm.txt"), ("psrr_db", "ac_ps.txt"), ("psrr_gnd_db", "ac_pg.txt")):
+            b = vectors.get(fname)
+            if b is not None and b.ndim == 2 and b.shape[1] >= 3 and len(b) > 2:
+                m[key] = float(20 * np.log10(adm / max(mag_at(b[:, 0], b[:, 1], b[:, 2], REJ_FREQ), 1e-30)))
+    tr = vectors.get("tran.txt")
+    if tr is not None and tr.ndim == 2 and tr.shape[1] >= 2 and len(tr) > 50:
+        th = float(tb.get("tran_half") or default_tran_half(cl))
+        step = float(tb.get("step", 0.2))
+        amp = step / 2
+        t, v = tr[:, 0], tr[:, 1]
+        t_fall = 1e-6 + th
+        rise = t < t_fall
+        sr_r, ts_r = slew_settle(t[rise], v[rise], vcm - amp, vcm + amp, 1e-6)
+        sr_f, ts_f = slew_settle(t, 2 * vcm - v, vcm - amp, vcm + amp, t_fall)   # falling edge mirrored about VCM
+        # Settling is measured to the waveform's own settled value, so an output that does not follow the
+        # step at all would look settled at t = 0: require the 10-90 % transition (slew defined) and a
+        # settled level within 10 % of the step from the ideal follower level on both edges.
+        track = (_tracks(t, v, 1e-6, t_fall, vcm + amp, step) and _tracks(t, v, t_fall, t_fall + th, vcm - amp, step))
+        if not track or sr_r is None or sr_f is None:
+            ts_r = ts_f = None
+        m["slew"] = min(sr_r, sr_f) if (sr_r is not None and sr_f is not None) else None
+        m["settle"] = max(ts_r, ts_f) if (ts_r is not None and ts_f is not None) else None
+        osc = any(_oscillating(t, v, a0, a1, step) for a0, a1 in ((1e-6, t_fall), (t_fall, t_fall + th)))
+        m["stable"] = 0.0 if osc else 1.0
+        if osc:
+            # The Bode margin of an internally unstable loop (e.g. right-half-plane poles of a local feedback
+            # loop) is not a stability measure: a follower that keeps oscillating has no phase margin.
+            m["pm"] = None
+        # hidden (underscore) search-shaping quantity: residual ringing and tracking error in 1 %-band units
+        m["_settle_err"] = max(
+            max(_tail_error(t, v, a0, a1, step),
+                abs(float(np.mean(_tail(t, v, a0, a1, frac=0.1))) - lvl) / (0.01 * step))
+            for a0, a1, lvl in ((1e-6, t_fall, vcm + amp), (t_fall, t_fall + th, vcm - amp)))
+    p = m.get("power")
+    if p and p > 0:
+        if m.get("ugbw"):
+            m["fom_s"] = (m["ugbw"] / 1e6) * (cl / 1e-12) / (p / 1e-3)      # AnalogGym FOM_S, MHz pF / mW
+        if m.get("slew"):
+            m["fom_l"] = (m["slew"] / 1e6) * (cl / 1e-12) / (p / 1e-3)      # AnalogGym FOM_L, V/us pF / mW
+    ops = {}
+    for k, val in sc.items():
+        if k.startswith("op:"):
+            _, dn, q = k.split(":")
+            ops.setdefault(dn, {})[q] = val
+    m["_ops"] = ops
+    return m
+
+
+# ---------------------------------------------------------------------------------------------- evaluate
+def evaluate_external(task: dict, netlist_text: str, conds=None, keep_ops=True, timeout=120.0):
+    """Same contract as :func:`spectra.sim.evaluate.evaluate` for ``external.kind == 'analoggym'`` tasks."""
+    from .evaluate import NOMINAL, EvalResult, check, cond_name
+
+    t0 = time.time()
+    ext = task.get("external") or {}
+    if ext.get("kind") != "analoggym":
+        raise ValueError(f"unsupported external evaluator {ext.get('kind')!r}")
+    try:
+        topo, params = parse_artefact(netlist_text)
+    except ArtefactError as exc:
+        return EvalResult("parse_error", errors=[str(exc)], seconds=time.time() - t0)
+    if topo != ext.get("topology"):
+        return EvalResult("parse_error", errors=[f"artefact topology {topo} does not match the task topology "
+                                                 f"{ext.get('topology')}"], seconds=time.time() - t0)
+    errs, warns = validate(topo, params)
+    if errs:
+        return EvalResult("erc_error", errors=errs, warnings=warns, seconds=time.time() - t0)
+    conds = conds or [NOMINAL]
+    tb = dict(task.get("tb", {}))
+    need = {s["metric"] for s in task["specs"]} if task.get("specs") and not task.get("full_analyses") else None
+    jobs, idx = [], []
+    for ci, c in enumerate(conds):
+        for net, files in build_decks(topo, params, c, tb, need, ops=keep_ops and ci == 0):
+            jobs.append((net, files))
+            idx.append(ci)
+    results = ng.run_many([j[0] for j in jobs], wrdata_files=tuple(sorted({f for _, fs in jobs for f in fs})),
+                          timeout=timeout)
+    res = EvalResult("ok", warnings=warns, n_sims=len(jobs))
+    worst, all_pass = 0.0, True
+    specs = task.get("specs", [])
+    for ci, c in enumerate(conds):
+        rs = [r for r, i in zip(results, idx) if i == ci]
+        name = cond_name(c)
+        if not all(r.ok for r in rs) and not any(r.vectors or r.scalars for r in rs):
+            res.per_cond[name] = {}
+            res.errors.append(f"{name}: simulation failed: " + "; ".join(r.error[:300] for r in rs if r.error))
+            chk, tot = check(specs, {})
+        else:
+            try:
+                m = measure(rs, c, tb, topo)
+            except Exception as exc:  # measurement crash -> failure with message
+                m = {"_ops": {}}
+                res.errors.append(f"{name}: measurement error: {type(exc).__name__}: {exc}")
+            if ci == 0 and keep_ops:
+                res.ops = m.get("_ops", {})
+            res.per_cond[name] = {k: v for k, v in m.items() if k != "_ops"}
+            chk, tot = check(specs, m)
+            for r in rs:
+                if r.error:
+                    res.warnings.append(f"{name}: {r.error[:200]}")
+        res.checks[name] = chk
+        worst = max(worst, tot)
+        all_pass = all_pass and all(p for _, p, _ in chk.values())
+    if not res.per_cond or all(not v for v in res.per_cond.values()):
+        res.status = "sim_error"
+    res.score = worst
+    res.passed = all_pass and res.status == "ok"
+    res.seconds = time.time() - t0
+    return res
diff --git a/spectra/sim/evaluate.py b/spectra/sim/evaluate.py
index 13310c5c..8f9e2edb 100644
--- a/spectra/sim/evaluate.py
+++ b/spectra/sim/evaluate.py
@@ -129,6 +129,9 @@ def check(specs, metrics):
 
 
 def evaluate(task: dict, netlist_text: str, conds=None, keep_ops=True, timeout=120.0) -> EvalResult:
+    if task.get("external"):     # external benchmark decks (e.g. AnalogGym amplifiers), same EvalResult contract
+        from .analoggym import evaluate_external
+        return evaluate_external(task, netlist_text, conds=conds, keep_ops=keep_ops, timeout=timeout)
     t0 = time.time()
     fam = FAMILIES[task["family"]]
     ports = task.get("ports", fam.PORTS)

```

</details>

## 8bef779ec2 .. a1103e8809

```
scripts/run_bench.py            |  9 +++++++++
 spectra/agent/sandbox_worker.py | 39 ++++++++++++++++++++++++++++++++++++---
 2 files changed, 45 insertions(+), 3 deletions(-)
```

<details><summary>diff</summary>

```diff
diff --git a/scripts/run_bench.py b/scripts/run_bench.py
index 6303a9d8..095a2ea7 100644
--- a/scripts/run_bench.py
+++ b/scripts/run_bench.py
@@ -315,7 +315,14 @@ def main():
                     help="Deliberately run tasks that carry a 'sizing' field without --strict-sizing (end-to-end "
                          "routing and budgets)")
     ap.add_argument("--shard", default="", help="i/n: run only jobs whose index modulo n equals i")
+    ap.add_argument("--sandbox-check", choices=("regex", "ast"), default="regex",
+                    help="how the design-program sandbox finds forbidden constructs (spectra/agent/sandbox_worker.py): "
+                         "'regex' (default; the pre-registered matrices) or 'ast' (syntax tree; no false positives on "
+                         "strings and comments)")
     a = ap.parse_args()
+    os.environ["SPECTRA_SANDBOX_CHECK"] = a.sandbox_check     # inherited by every cell and sandbox subprocess
+    if _ngspice_version() is None:        # every cell would crash at its first simulation and be recorded as a crash
+        raise SystemExit("ERROR: ngspice not found (install it or set SPECTRA_NGSPICE); no cells were run")
     tasks = [json.loads(l) for l in open(a.tasks)]
     if a.filter:
         tasks = [t for t in tasks if re.search(a.filter, t["id"])]
@@ -363,6 +370,8 @@ def main():
     run_info = {"code_commit": _git("rev-parse", "HEAD"), "code_dirty": None if dirty is None else bool(dirty),
                 "code_sha256": _code_sha256(), "strict_sizing": a.strict_sizing,
                 "cell_timeout_s": CELL_TIMEOUT_S, "cell_max_rss_mb": CELL_MAX_RSS_MB}
+    if a.sandbox_check != "regex":        # recorded only when it differs from the pre-registered default
+        run_info["sandbox_check"] = a.sandbox_check
 
     def do(job):
         m, tag, t, s, out = job
diff --git a/spectra/agent/sandbox_worker.py b/spectra/agent/sandbox_worker.py
index aa01bee3..1b83725f 100644
--- a/spectra/agent/sandbox_worker.py
+++ b/spectra/agent/sandbox_worker.py
@@ -2,7 +2,7 @@
     python -m spectra.agent.sandbox_worker <program.py> <jobs.json> <out.json>
 jobs.json: {"spec": {...}, "params": [ {name: value}, ... ] }  (empty dict -> PARAMS initial values)
 """
-import json, math, re, sys, traceback
+import ast, json, math, os, re, sys, traceback
 
 import numpy as np
 
@@ -20,6 +20,39 @@ SAFE_BUILTINS = {k: __builtins__[k] if isinstance(__builtins__, dict) else getat
                  if (k in __builtins__ if isinstance(__builtins__, dict) else hasattr(__builtins__, k))}
 FORBIDDEN = re.compile(r"\b(import|open|exec|eval|compile|globals|locals|getattr|setattr|delattr|vars|breakpoint|input)\b"
                        r"|__(import|builtins|class|subclasses|globals|code|dict|bases|mro|loader|spec|getattribute)__")
+# The regex above also matches these words inside strings and comments (a node named "input", a comment about the
+# "open-loop" gain), so it rejects valid programs.  SPECTRA_SANDBOX_CHECK=ast checks the syntax tree instead: it rejects
+# import statements, the banned names used as identifiers and the banned dunder attributes, and nothing else.  Every
+# program the regex accepts is accepted by the tree check (each construct it rejects contains a regex match), so the
+# two modes differ only on programs the regex rejected.  The pre-registered matrices run the default (regex) mode.
+BANNED_NAMES = {"open", "exec", "eval", "compile", "globals", "locals", "getattr", "setattr", "delattr", "vars",
+                "breakpoint", "input", "__import__", "__builtins__"}
+BANNED_DUNDERS = {f"__{w}__" for w in ("import", "builtins", "class", "subclasses", "globals", "code", "dict", "bases",
+                                       "mro", "loader", "spec", "getattribute")}
+
+
+def forbidden_construct(src: str, mode: str | None = None):
+    """Return the first forbidden construct in ``src`` (a short description) or None."""
+    mode = mode or os.environ.get("SPECTRA_SANDBOX_CHECK", "regex")
+    if mode != "ast":
+        bad = FORBIDDEN.search(src)
+        return bad.group(0) if bad else None
+    try:
+        tree = ast.parse(src)
+    except SyntaxError:
+        return None                      # compile() below reports the syntax error with its usual traceback
+    for node in ast.walk(tree):
+        if isinstance(node, (ast.Import, ast.ImportFrom)):
+            return f"import (line {node.lineno})"
+        if isinstance(node, ast.Name) and node.id in BANNED_NAMES:
+            return f"{node.id} (line {node.lineno})"
+        if isinstance(node, ast.Attribute) and node.attr in BANNED_DUNDERS:
+            return f"{node.attr} (line {node.lineno})"
+        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name in BANNED_NAMES:
+            return f"{node.name} (line {node.lineno})"
+        if isinstance(node, ast.arg) and node.arg in BANNED_NAMES:
+            return f"{node.arg} (line {node.lineno})"
+    return None
 
 
 API_HINT = ("\n[API reminder] design(p, lut, spec) must return (Netlist, predictions). Size devices with "
@@ -31,9 +64,9 @@ API_HINT = ("\n[API reminder] design(p, lut, spec) must return (Netlist, predict
 def main(prog_path, jobs_path, out_path):
     src = open(prog_path).read()
     jobs = json.load(open(jobs_path))
-    bad = FORBIDDEN.search(src)
+    bad = forbidden_construct(src)
     if bad:
-        json.dump({"ok": False, "error": f"forbidden construct '{bad.group(0)}': programs may not import modules or use "
+        json.dump({"ok": False, "error": f"forbidden construct '{bad}': programs may not import modules or use "
                    f"I/O/introspection. Pre-imported names: math, np, Netlist, par, db, PI, UT; the gm/Id sizer is the "
                    f"`lut` argument of design(p, lut, spec): lut.size(dev, gm_id, L, Id, vds, vsb)."}, open(out_path, "w"))
         return

```

</details>

## a1103e8809 .. 026c9724b6

```
scripts/run_bench.py             | 7 +++++++
 spectra/baselines/sizing_rows.py | 7 +++++++
 2 files changed, 14 insertions(+)
```

<details><summary>diff</summary>

```diff
diff --git a/scripts/run_bench.py b/scripts/run_bench.py
index 095a2ea7..b0fa8ace 100644
--- a/scripts/run_bench.py
+++ b/scripts/run_bench.py
@@ -319,8 +319,13 @@ def main():
                     help="how the design-program sandbox finds forbidden constructs (spectra/agent/sandbox_worker.py): "
                          "'regex' (default; the pre-registered matrices) or 'ast' (syntax tree; no false positives on "
                          "strings and comments)")
+    ap.add_argument("--baseline-pvt", choices=("exchange", "fixed3"), default="exchange",
+                    help="corner protocol of the external fixed-topology rows on robust tasks: 'exchange' (default; the "
+                         "shared protocol of every matrix) or 'fixed3' (exploratory study: fixed screening set, "
+                         "failures never promoted)")
     a = ap.parse_args()
     os.environ["SPECTRA_SANDBOX_CHECK"] = a.sandbox_check     # inherited by every cell and sandbox subprocess
+    os.environ["SPECTRA_BASELINE_PVT"] = a.baseline_pvt
     if _ngspice_version() is None:        # every cell would crash at its first simulation and be recorded as a crash
         raise SystemExit("ERROR: ngspice not found (install it or set SPECTRA_NGSPICE); no cells were run")
     tasks = [json.loads(l) for l in open(a.tasks)]
@@ -372,6 +377,8 @@ def main():
                 "cell_timeout_s": CELL_TIMEOUT_S, "cell_max_rss_mb": CELL_MAX_RSS_MB}
     if a.sandbox_check != "regex":        # recorded only when it differs from the pre-registered default
         run_info["sandbox_check"] = a.sandbox_check
+    if a.baseline_pvt != "exchange":
+        run_info["baseline_pvt"] = a.baseline_pvt
 
     def do(job):
         m, tag, t, s, out = job
diff --git a/spectra/baselines/sizing_rows.py b/spectra/baselines/sizing_rows.py
index 41dc6092..646ea839 100644
--- a/spectra/baselines/sizing_rows.py
+++ b/spectra/baselines/sizing_rows.py
@@ -23,6 +23,7 @@ from __future__ import annotations
 import inspect
 import json
 import math
+import os
 
 import numpy as np
 
@@ -181,6 +182,12 @@ class Row:
         self.build = T[task["sizing"]["template"]]["build"]
         self.robust = bool(task.get("robust"))
         self.cx = CornerExchange(task) if self.robust else None
+        if self.robust and os.environ.get("SPECTRA_BASELINE_PVT", "exchange") == "fixed3":
+            # Exploratory corner-protocol study only (run_bench --baseline-pvt fixed3): the fixed screening set of
+            # SPECTRA's fixed3 ablation, acceptance by the same early-exit oracle, failures never promoted.
+            self.cx = CornerExchange(task, promote_failures=False)
+            self.cx.active = [NOMINAL, {"corner": "ss", "temp": 125, "vdd": 1.8},
+                              {"corner": "ff", "temp": -40, "vdd": 1.8}]
         self.rng = np.random.default_rng(seed + 4242)
         self.success_net = None
         self.history = []         # (x, effective score, ev, net)

```

</details>
