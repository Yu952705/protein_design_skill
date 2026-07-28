import argparse
import toolkit as tk

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdb", required=True)
    ap.add_argument("--mutations", required=True,
                     help='格式: "26:TRP,30:ALA"')
    ap.add_argument("--radius", type=float, default=6.0)
    ap.add_argument("--out_dir", default="./pyrosetta_out")
    args = ap.parse_args()

    out_dir = tk.ensure_outdir(args.out_dir)
    pose = tk.load_pose(args.pdb)
    sf = tk.get_scorefxn()

    mut_dict = {}
    for item in args.mutations.split(","):
        resnum, aa3 = item.split(":")
        mut_dict[int(resnum)] = aa3.strip().upper()

    result = tk.mutate_residues(pose, mut_dict, sf, radius=args.radius)

    out_pdb = f"{out_dir}/mutant_{'_'.join(result['mutations'])}.pdb"
    result["pose"].dump_pdb(out_pdb)

    print(f"Mutations: {result['mutations']}")
    print(f"Score before: {result['score_before']:.2f}")
    print(f"Score after:  {result['score_after']:.2f}")
    print(f"ddG: {result['ddG']:+.2f}")
    print(f"Saved: {out_pdb}")

    tk.save_json(result, f"{out_dir}/mutation_result.json")

if __name__ == "__main__":
    main()
