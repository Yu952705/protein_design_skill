import argparse
import toolkit as tk

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdb", required=True)
    ap.add_argument("--cst_file", required=True)
    ap.add_argument("--mutations", default=None,
                     help='可选，格式同cli_mutate: "26:TRP"')
    ap.add_argument("--out_dir", default="./pyrosetta_out")
    args = ap.parse_args()

    out_dir = tk.ensure_outdir(args.out_dir)
    pose = tk.load_pose(args.pdb)
    tk.add_constraints_from_file(pose, args.cst_file)

    sf = tk.get_scorefxn(cst_weight=1.0)

    if args.mutations:
        mut_dict = {}
        for item in args.mutations.split(","):
            resnum, aa3 = item.split(":")
            mut_dict[int(resnum)] = aa3.strip().upper()
        result = tk.mutate_residues(pose, mut_dict, sf, radius=6.0)
        pose = result["pose"]
        print(f"ddG (with constraints): {result['ddG']:+.2f}")

    violation = tk.get_constraint_violation(pose, sf)
    print(f"Constraint violation energy: {violation:.2f}")
    if violation > 5:
        print("WARNING: 催化几何可能已被明显破坏！")

    out_pdb = f"{out_dir}/constrained_structure.pdb"
    pose.dump_pdb(out_pdb)
    print(f"Saved: {out_pdb}")

if __name__ == "__main__":
    main()
