import argparse
import toolkit as tk

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdb", required=True)
    ap.add_argument("--center_res", type=int, required=True,
                     help="活性中心/关注区域中心残基编号")
    ap.add_argument("--radius", type=float, default=8.0)
    ap.add_argument("--out_dir", default="./pyrosetta_out")
    args = ap.parse_args()

    out_dir = tk.ensure_outdir(args.out_dir)
    pose = tk.load_pose(args.pdb)
    sf = tk.get_scorefxn()

    results = tk.alanine_scan(pose, args.center_res, sf, radius=args.radius)

    print(f"Alanine scan around residue {args.center_res} (radius={args.radius}A)")
    print(f"{'resnum':>6} {'wt_aa':>5} {'ddG_ala':>10}")
    for r in results:
        flag = " <- HOTSPOT" if r["ddG_ala"] > 3 else ""
        print(f"{r['resnum']:>6} {r['wt_aa']:>5} {r['ddG_ala']:>10.2f}{flag}")

    tk.save_json(results, f"{out_dir}/alascan_{args.center_res}.json")

if __name__ == "__main__":
    main()
