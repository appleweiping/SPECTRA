# FINAL_PROPOSAL: SPECTRA v2 method (frozen for the 2027 matrices)

## Task

A task is T = (x_NL, P, B, S, C_eval): a natural-language specification, a port interface, a
family testbench suite, constraints S = {(s, op_s, tau_s)} with op in {>=, <=, range}, and a
verification grid C_eval ({TT} for nominal tasks, the 45-condition grid
{TT,FF,SS,SF,FS} x {-40,27,125 C} x {1.62,1.80,1.98 V} for robust tasks). The synthesizer returns a
SKY130 subcircuit N built from foundry primitives. Success means every constraint holds on every
condition of C_eval in an independent re-simulation. Budgets: B_LLM calls and B_sim condition
evaluations (one testbench suite at one condition = one unit).

Fixed-topology tasks additionally fix a parametric netlist N(x) with raw variables x in a box X
(W, L, R, C, ratios); every framework receives the same N(x), X, task text and budget.

Normalized shortfall: v_s(m) = max(0, log10(tau/m)) (or log10(m/tau)) for scale metrics, the
relative linear gap for linear/dB metrics, the normalized out-of-interval distance for ranges, each
capped at 2. Condition violation V_c(N) = sum_s v_s(m_{s,c}(N)); grid violation
V_C(N) = max_{c in C} V_c(N).

## C1. Executable design-intent programs

End-to-end: the LLM writes `PARAMS` (3-12 bounded intent variables: gm/Id, L, branch currents,
Cc, ratios) and `design(p, lut, spec) -> (netlist, predictions)`. Devices are sized by
`lut.size(dev, gm/Id, L, I_D, V_DS, V_SB)`, which inverts BSIM4 tables (5 corners x 3 temperatures,
11 L x 10 V_DS x 5 V_SB x 181 V_GS) to W = W_ref * I_D / J_D*(gm/Id, L, V_DS, V_SB).

Fixed topology (new in v2): the LLM writes `lift(p, lut, spec) -> (x, predictions)` that maps a few
intent variables to every raw template variable, e.g. W1 from lut.size of the input pair at the
chosen gm/Id and I_tail/2, the tail mirror ratio k5 = I_tail / I_ref, the filter capacitors from
(f0, Q). The search space becomes the intent box; mirror ratios, matched pairs and current budgets
stay consistent for every candidate because the program re-executes per candidate. Values outside X
are clipped and reported to the diagnosis. Programs run in a sandbox (no imports, no I/O).

## C2. Four-channel causal diagnosis

For a failed evaluation: (1) shortfall table (target, simulated, predicted, v_s); (2) operating-region
map from the TT operating point (saturation / edge / triode / subthreshold / off with V_DS - V_dsat
margins); (3) prediction-to-simulation discrepancies of the program's own predictions; (4) knob
attribution. End-to-end uses finite-difference violation derivatives over up to eight knobs (charged);
the fixed-topology path uses free archive attribution: a least-squares fit of the search objective
against unit coordinates of all candidates already simulated in the current space (zero extra
simulations). Seventeen deterministic rules map flagged devices and failing specs to hypotheses.

## C3. Hierarchical repair with trust-region intent refinement

After each search tranche the LLM receives the diagnosis, retrieved family cards and a six-step
trace, and picks EDIT (rewrite the program: topology/bias/sizing equations, or the lifting
parameterization) or REFINE (keep the program, optionally move bounds and the incumbent);
end-to-end also allows DECLARE-INFEASIBLE. REFINE runs CMA-ES in normalized intent coordinates
inside a box trust region around the incumbent; the radius grows after improvement, shrinks after a
stall, and opens to the whole box while the incumbent is far from feasibility (violation >= 1). The
search objective adds a log-compressed uncapped distance beyond the violation cap so the landscape is
not flat far from feasibility; pass/fail always uses the capped verifier violation. When intent
search stalls twice or a quarter of the budget remains, a final tranche continues in the raw box
around the lifted incumbent (raw polish).

## C4. Risk-ordered corner exchange (robust tasks)

PVT closure is the semi-infinite-style minimax problem min_p max_{c in C_PVT} V_c(N(p)) = 0 over a
finite grid. Simulating C_PVT for every candidate costs |C_PVT| = 45 units. SPECTRA keeps an active
set A (initially {TT}, capacity 6) and:

1. Corner-shift forecast. For each spec s, metric shifts relative to TT in the violation's transformed
   space (log10 for scale metrics) follow main effects over the factorial grid,
   delta_{s,c} = a_s[proc(c)] + b_s[temp(c)] + d_s[vdd(c)], fitted by ridge regression from every
   simulated non-TT condition of the run. The forecast metric is m_{s,TT}(p) (+) delta_{s,c}.
2. Restricted objective. A candidate is simulated on A only and scored by
   J_A(p) = max( max_{c in A} V_c(p), 0.7 * max_{c not in A} V^_c(p) ), the forecast term acting as a
   learned guard band.
3. Separation oracle. A candidate that passes every corner of A is simulated on the remaining corners
   in decreasing forecast risk (designer prior before any data), in batches of four, and the oracle
   stops at the first batch with a failure. Only a full pass simulates all 45 conditions.
4. Exchange. Failing corners enter A; when |A| exceeds its capacity the corner with the lowest
   forecast risk leaves (TT stays). The shift model is refitted after every simulated condition.

The end-to-end agent uses the same oracle after a TT pass and in REFINE; external rows receive the
generic alternative (protocol v2): search on three practitioner corners, charged full-grid acceptance
on a proxy pass, promotion of the two worst failing corners.

## Training and inference

No component is trained offline. The only fitted model is the corner-shift regression, fitted online
from the run's own simulations. Every simulation (search, sensitivities, verification batches) is
charged to B_sim; every LLM request is charged to B_LLM. The returned netlist is re-simulated by an
out-of-loop verifier on C_eval (and by 100-sample Pelgrom Monte Carlo for robust designs in the
mismatch study), outside the method's budget.
