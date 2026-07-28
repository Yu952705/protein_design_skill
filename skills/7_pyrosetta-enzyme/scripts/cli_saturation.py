import argparse
import toolkit as tk

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdb", required=True)
    ap.add_argument("--resnum", type=int, required=True)
    ap.add_argument("--radius", type=float, default=6.0)
    ap.add_argument("--out_dir", default="./pyrosetta_out")
    args = ap.parse_args()

    out_dir = tk.ensure_outdir(args.out_dir)
    pose = tk.load_pose(args.pdb)
    sf = tk.get_scorefxn()

    scan = tk.saturation_scan(pose, args.resnum, sf, radius=args.radius)

    print(f"WT at {args.resnum}: {scan['wt_aa']}")
    for r in scan["results"]:
        print(f"  {r['aa1']} ({r['aa3']}): ddG={r['ddG']}")

    tk.save_json(scan, f"{out_dir}/saturation_{args.resnum}.json")
    print(f"Saved JSON: {out_dir}/saturation_{args.resnum}.json")
    print("提示: 用 cli_plot.py --type saturation 生成柱状图")

if __name__ == "__main__":
    main()
