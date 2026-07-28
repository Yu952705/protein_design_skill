import argparse
import toolkit as tk

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdb", required=True)
    ap.add_argument("--candidates", required=True,
                     help='格式: "15:SER,58:PHE,102:VAL"')
    ap.add_argument("--radius", type=float, default=6.0)
    ap.add_argument("--out_dir", default="./pyrosetta_out")
    args = ap.parse_args()

    out_dir = tk.ensure_outdir(args.out_dir)
    pose = tk.load_pose(args.pdb)
    sf = tk.get_scorefxn()

    cands = []
    for item in args.candidates.split(","):
        resnum, aa3 = item.split(":")
        cands.append((int(resnum), aa3.strip().upper()))

    results = tk.combinatorial_scan(pose, cands, sf, radius=args.radius)

    print(f"{'combo':<30} {'ddG_actual':>10} {'expected':>10} {'epistasis':>10}")
    for r in results:
        combo_str = "+".join(r["combo"])
        tag = " (synergy)" if r["epistasis"] < -1 else (" (antagonism)" if r["epistasis"] > 1 else "")
        print(f"{combo_str:<30} {r['ddG_actual']:>10.2f} {r['ddG_expected_additive']:>10.2f} {r['epistasis']:>10.2f}{tag}")

    tk.save_json(results, f"{out_dir}/combo_scan.json")

if __name__ == "__main__":
    main()
