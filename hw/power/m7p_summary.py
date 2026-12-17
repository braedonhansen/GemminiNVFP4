"""M7.P: energy per multiply-add from fetched Joules reports.

usage: python m7p_summary.py <reports-root> [suffix]
  <reports-root> holds out-<job><suffix>/ folders (the job's reports/ copied with scp), e.g. C:\\Users\\user\\nvfp4-jobs
  suffix: "" for the ungated M7.P1 runs, "-cg" for the clock-gated M7.P2 runs
Prints, per design: power, energy, pJ/MAC, the register (flip-flop) share, and pJ/MAC of the main blocks.
Cycles are the kernel windows from docs/M7.P1-jobs.md (Joules window rescaled to 5 ns); MACs = 64*64*512.
"""
import os
import re
import sys

JOBS = {"int8-stock-b": 14739, "nvfp4-a": 19854, "mxfp4-a": 13119, "mxfp8-a": 27514, "fp32-stock-a": 139329}
MACS = 64 * 64 * 512
CLK_S = 5e-9
BLOCKS = ["/Gemmini/ex_controller/mesh", "/Gemmini/mx_requantizer", "/Gemmini/spad/acc_mems_0",
          "/Gemmini/spad/acc_mems_1", "/Gemmini/spad/acc_adders"]


def total_power(path):
    cats = {}
    for line in open(path):
        f = line.split()
        if len(f) >= 6 and f[0] in ("memory", "register", "logic", "clock", "latch", "Subtotal"):
            cats[f[0]] = float(f[4])
    return cats


def hier_power(path):
    out = {}
    for line in open(path):
        f = line.split()
        if len(f) >= 8 and f[-1].startswith("/Gemmini"):
            out[f[-1]] = float(f[5])
    return out


def main():
    root = sys.argv[1]
    suffix = sys.argv[2] if len(sys.argv) > 2 else ""
    for job, cycles in JOBS.items():
        d = os.path.join(root, f"out-{job}{suffix}")
        if not os.path.isdir(d):
            print(f"{job}{suffix}: no reports at {d}")
            continue
        t = cycles * CLK_S
        pj = lambda mw: mw * 1e-3 * t / MACS * 1e12
        cats = total_power(os.path.join(d, "power_total.rpt"))
        h = hier_power(os.path.join(d, "power_by_hier_l2.rpt"))
        tot = cats["Subtotal"]
        parts = " ".join(f"{k}={pj(v):.2f}" for k, v in cats.items() if k != "Subtotal" and v > 0)
        blocks = " ".join(f"{b.split('/')[-1]}={pj(h[b]):.2f}" for b in BLOCKS if b in h)
        print(f"{job}{suffix}: {tot:.1f} mW, {tot * 1e-3 * t * 1e6:.1f} uJ, {pj(tot):.2f} pJ/MAC | by type pJ/MAC: {parts} | "
              f"register share {cats.get('register', 0) / tot:.0%} | blocks pJ/MAC: {blocks}")


if __name__ == "__main__":
    main()
