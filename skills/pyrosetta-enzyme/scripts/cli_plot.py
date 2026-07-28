import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import json
import toolkit as tk


def plot_energy_breakdown(pose_wt, pose_mut, scorefxn, out_path, title):
    from pyrosetta.rosetta.core.scoring import ScoreType
    terms = ['fa_atr','fa_rep','fa_sol','fa_elec',
             'hbond_sr_bb','hbond_lr_bb','hbond_bb_sc','hbond_sc',
             'fa_dun','rama_prepro']
    scorefxn(pose_wt); scorefxn(pose_mut)
    names, wt_vals, mut_vals = [], [], []
    for t in terms:
        st = getattr(ScoreType, t)
        w = scorefxn.get_weight(st)
        wv = pose_wt.energies().total_energies()[st] * w
        mv = pose_mut.energies().total_energies()[st] * w
        if abs(wv) > 1e-3 or abs(mv) > 1e-3:
            names.append(t); wt_vals.append(wv); mut_vals.append(mv)

    x = np.arange(len(names)); w = 0.35
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.bar(x - w/2, wt_vals, w, label="WT", color="steelblue")
    ax.bar(x + w/2, mut_vals, w, label="Mutant", color="indianred")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(x); ax.set_xticklabels(names, rotation=30, ha="right")
    ax.set_ylabel("Weighted energy (REU)")
    ax.set_title(title); ax.legend(); ax.grid(alpha=0.3, axis="y")
    plt.tight_layout(); plt.savefig(out_path, dpi=150); plt.close()


def plot_structural_compare(pose_wt, pose_mut, target_res, out_path, window=5):
    start = max(1, target_res - window)
    end = min(pose_wt.total_residue(), target_res + window)
    wt_pts, mut_pts = [], []
    for i in range(start, end + 1):
        p1 = pose_wt.residue(i).xyz("CA")
        p2 = pose_mut.residue(i).xyz("CA")
        wt_pts.append([p1.x, p1.y, p1.z])
        mut_pts.append([p2.x, p2.y, p2.z])
    wt_pts, mut_pts = np.array(wt_pts), np.array(mut_pts)

    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111, projection="3d")
    ax.plot(*wt_pts.T, "b-o", label="WT")
    ax.plot(*mut_pts.T, "r-s", label="Mutant")
    idx = target_res - start
    ax.scatter(*wt_pts[idx], c="blue", s=250, marker="*", edgecolors="k")
    ax.scatter(*mut_pts[idx], c="red", s=250, marker="*", edgecolors="k")
    ax.set_title(f"Backbone CA around residue {target_res}")
    ax.legend()
    plt.tight_layout(); plt.savefig(out_path, dpi=150); plt.close()


def plot_rama_compare(pose_wt, pose_mut, out_path):
    def extract(p):
        return [(p.phi(i), p.psi(i)) for i in range(1, p.total_residue() + 1)]
    wt_pts, mut_pts = extract(pose_wt), extract(pose_mut)

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.scatter(*zip(*wt_pts), c="blue", s=30, alpha=0.6, label="WT")
    ax.scatter(*zip(*mut_pts), c="red", s=40, marker="x", label="Mutant")
    ax.set_xlim(-180, 180); ax.set_ylim(-180, 180)
    ax.set_xlabel("phi (deg)"); ax.set_ylabel("psi (deg)")
    ax.set_title("Ramachandran: WT vs Mutant")
    ax.legend(); ax.grid(alpha=0.3)
    plt.tight_layout(); plt.savefig(out_path, dpi=150); plt.close()


def plot_saturation_bar(json_path, out_path):
    with open(json_path) as f:
        data = json.load(f)
    labels = [r["aa1"] for r in data["results"]]
    ddgs = [r["ddG"] if r["ddG"] is not None else np.nan for r in data["results"]]
    colors = ["#2ca02c" if d < 0 else "#d62728" for d in ddgs]

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(labels, ddgs, color=colors, edgecolor="black")
    ax.axhline(0, color="black", lw=1)
    ax.set_title(f"Saturation scan at residue {data['resnum']} (WT={data['wt_aa']})")
    ax.set_ylabel("ddG (REU)")
    ax.grid(alpha=0.3, axis="y")
    plt.tight_layout(); plt.savefig(out_path, dpi=150); plt.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", required=True,
                     choices=["energy", "structure", "rama", "saturation"])
    ap.add_argument("--wt_pdb")
    ap.add_argument("--mut_pdb")
    ap.add_argument("--json_path")
    ap.add_argument("--target_res", type=int)
    ap.add_argument("--out_dir", default="./pyrosetta_out")
    ap.add_argument("--title", default="Comparison")
    args = ap.parse_args()

    out_dir = tk.ensure_outdir(args.out_dir)
    sf = tk.get_scorefxn()

    if args.type == "saturation":
        out_path = f"{out_dir}/saturation_bar.png"
        plot_saturation_bar(args.json_path, out_path)
    else:
        pose_wt = tk.load_pose(args.wt_pdb)
        pose_mut = tk.load_pose(args.mut_pdb)
        if args.type == "energy":
            out_path = f"{out_dir}/energy_compare.png"
            plot_energy_breakdown(pose_wt, pose_mut, sf, out_path, args.title)
        elif args.type == "structure":
            out_path = f"{out_dir}/structure_compare.png"
            plot_structural_compare(pose_wt, pose_mut, args.target_res, out_path)
        elif args.type == "rama":
            out_path = f"{out_dir}/rama_compare.png"
            plot_rama_compare(pose_wt, pose_mut, out_path)

    print(f"Saved: {out_path}")

if __name__ == "__main__":
    main()
