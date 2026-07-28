import argparse
import toolkit as tk

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdb", required=True)
    ap.add_argument("--params", required=True, nargs="+",
                     help="配体.params文件路径(可多个)")
    ap.add_argument("--ligand_resnum", type=int, required=True)
    ap.add_argument("--pocket_res", type=int, required=True)
    ap.add_argument("--n_trials", type=int, default=200)
    ap.add_argument("--out_dir", default="./pyrosetta_out")
    args = ap.parse_args()

    out_dir = tk.ensure_outdir(args.out_dir)
    pose = tk.load_pose_with_ligand(args.pdb, args.params)
    sf = tk.get_scorefxn()

    result = tk.simple_ligand_dock(
        pose, args.ligand_resnum, args.pocket_res, sf,
        n_trials=args.n_trials
    )

    out_pdb = f"{out_dir}/docked_ligand.pdb"
    result["pose"].dump_pdb(out_pdb)
    print(f"Binding score: {result['binding_score']:.2f}")
    print(f"Saved: {out_pdb}")
    print("提示: 这是简化对接，正式项目建议用RosettaLigand完整协议")

if __name__ == "__main__":
    main()
