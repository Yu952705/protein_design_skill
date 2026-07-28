import argparse
import toolkit as tk

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdb", required=True)
    ap.add_argument("--out_dir", default="./pyrosetta_out")
    args = ap.parse_args()

    out_dir = tk.ensure_outdir(args.out_dir)
    pose = tk.load_pose(args.pdb)
    sf = tk.get_scorefxn()

    report = tk.full_energy_diagnosis(pose, sf)

    print(f"Total score: {report['total']:.2f}")
    for k in ['fa_atr','fa_rep','fa_sol','fa_elec','fa_dun','rama_prepro']:
        print(f"  {k}: {report[k]:.2f}")
    print(f"Worst residue: #{report['worst_residue']['resnum']} "
          f"({report['worst_residue']['resname']}), "
          f"energy={report['worst_residue']['energy']:.2f}")
    if report["clash_warning"]:
        print("WARNING: significant steric clashes detected (fa_rep>20)")
    if report["rama_warning"]:
        print("WARNING: backbone angles may be unfavorable (rama_prepro>15)")

    tk.save_json(report, f"{out_dir}/energy_report.json")

if __name__ == "__main__":
    main()
