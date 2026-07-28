"""PyRosetta enzyme engineering core toolkit."""
import os
import json
import numpy as np
import pyrosetta

pyrosetta.init("-mute all")

from pyrosetta.rosetta.protocols.simple_moves import MutateResidue
from pyrosetta.rosetta.protocols.minimization_packing import (
    MinMover, PackRotamersMover
)
from pyrosetta.rosetta.core.kinematics import MoveMap
from pyrosetta.rosetta.core.pack.task import TaskFactory
from pyrosetta.rosetta.core.pack.task.operation import (
    RestrictToRepacking, OperateOnResidueSubset, PreventRepackingRLT
)
from pyrosetta.rosetta.core.select.residue_selector import (
    ResidueIndexSelector, NeighborhoodResidueSelector, NotResidueSelector
)
from pyrosetta.rosetta.core.scoring import ScoreType

ALL_AA3 = ['ALA','ARG','ASN','ASP','CYS','GLN','GLU','GLY','HIS','ILE',
           'LEU','LYS','MET','PHE','PRO','SER','THR','TRP','TYR','VAL']
ALL_AA1 = ['A','R','N','D','C','Q','E','G','H','I',
           'L','K','M','F','P','S','T','W','Y','V']
AA3_TO_1 = dict(zip(ALL_AA3, ALL_AA1))


def load_pose(pdb_path):
    return pyrosetta.pose_from_pdb(pdb_path)


def get_scorefxn(name="ref2015", cst_weight=None):
    sf = pyrosetta.create_score_function(name)
    if cst_weight is not None:
        sf.set_weight(ScoreType.atom_pair_constraint, cst_weight)
        sf.set_weight(ScoreType.angle_constraint, cst_weight)
        sf.set_weight(ScoreType.dihedral_constraint, cst_weight)
    return sf


def pdb_to_pose_number(pose, chain, pdb_resnum):
    return pose.pdb_info().pdb2pose(chain, pdb_resnum)


def repack_around(pose, scorefxn, resnums, radius=6.0):
    if isinstance(resnums, int):
        resnums = [resnums]
    centers = ResidueIndexSelector(",".join(str(r) for r in resnums))
    neighborhood = NeighborhoodResidueSelector(centers, radius, True)
    not_neighborhood = NotResidueSelector(neighborhood)

    tf = TaskFactory()
    tf.push_back(RestrictToRepacking())
    tf.push_back(OperateOnResidueSubset(PreventRepackingRLT(), not_neighborhood))
    task = tf.create_task_and_apply_taskoperations(pose)
    PackRotamersMover(scorefxn, task).apply(pose)


def minimize_sidechains(pose, scorefxn, allow_bb=False):
    mm = MoveMap()
    mm.set_bb(allow_bb)
    mm.set_chi(True)
    MinMover(mm, scorefxn, 'lbfgs_armijo_nonmonotone', 0.01, True).apply(pose)


def mutate_residues(pose, mutations, scorefxn, radius=6.0, allow_bb=False):
    work_pose = pose.clone()
    score_before = scorefxn(work_pose)

    items = mutations.items() if hasattr(mutations, "items") else mutations
    resnums, log = [], []
    for resnum, aa3 in items:
        old_aa = work_pose.residue(resnum).name3()
        MutateResidue(resnum, aa3).apply(work_pose)
        resnums.append(resnum)
        log.append(f"{AA3_TO_1.get(old_aa,'X')}{resnum}{AA3_TO_1.get(aa3,'X')}")

    repack_around(work_pose, scorefxn, resnums, radius=radius)
    minimize_sidechains(work_pose, scorefxn, allow_bb=allow_bb)

    score_after = scorefxn(work_pose)
    return {
        "pose": work_pose,
        "score_before": score_before,
        "score_after": score_after,
        "ddG": score_after - score_before,
        "mutations": log,
    }


def saturation_scan(pose, resnum, scorefxn, radius=6.0):
    wt_aa = pose.residue(resnum).name3()
    results, poses = [], {}
    for aa3, aa1 in zip(ALL_AA3, ALL_AA1):
        try:
            r = mutate_residues(pose, {resnum: aa3}, scorefxn, radius=radius)
            results.append({"aa1": aa1, "aa3": aa3, "ddG": r["ddG"]})
            poses[aa3] = r["pose"]
        except Exception as e:
            results.append({"aa1": aa1, "aa3": aa3, "ddG": None, "error": str(e)})
    return {"wt_aa": wt_aa, "resnum": resnum, "results": results, "poses": poses}


def alanine_scan(pose, center_res, scorefxn, radius=8.0, exclude_gly_pro=True):
    centers = ResidueIndexSelector(str(center_res))
    neighborhood = NeighborhoodResidueSelector(centers, radius, True)
    vec = neighborhood.apply(pose)

    targets = [i for i in range(1, pose.total_residue() + 1) if vec[i]]

    results = []
    for resnum in targets:
        wt_aa = pose.residue(resnum).name3()
        if wt_aa == "ALA":
            continue
        if exclude_gly_pro and wt_aa in ("GLY", "PRO"):
            continue
        r = mutate_residues(pose, {resnum: "ALA"}, scorefxn, radius=6.0)
        results.append({
            "resnum": resnum, "wt_aa": wt_aa,
            "ddG_ala": r["ddG"]
        })
    results.sort(key=lambda x: -x["ddG_ala"])
    return results


def combinatorial_scan(pose, candidate_mutations, scorefxn, radius=6.0):
    from itertools import combinations
    n = len(candidate_mutations)
    all_results = []

    singles = {}
    for resnum, aa3 in candidate_mutations:
        r = mutate_residues(pose, {resnum: aa3}, scorefxn, radius=radius)
        singles[(resnum, aa3)] = r["ddG"]

    for size in range(1, n + 1):
        for combo in combinations(candidate_mutations, size):
            mut_dict = {r: a for r, a in combo}
            r = mutate_residues(pose, mut_dict, scorefxn, radius=radius)
            expected = sum(singles[c] for c in combo)
            actual = r["ddG"]
            all_results.append({
                "combo": [f"{r_}:{a_}" for r_, a_ in combo],
                "ddG_actual": actual,
                "ddG_expected_additive": expected,
                "epistasis": actual - expected,
                "pose": r["pose"],
            })
    return all_results


def add_constraints_from_file(pose, cst_file):
    from pyrosetta.rosetta.protocols.constraint_movers import ConstraintSetMover
    setter = ConstraintSetMover()
    setter.constraint_file(cst_file)
    setter.apply(pose)
    return pose


def make_distance_constraint(pose, atom1_res, atom1_name, atom2_res, atom2_name,
                               target_dist, stddev=0.3):
    from pyrosetta.rosetta.core.scoring.constraints import AtomPairConstraint
    from pyrosetta.rosetta.core.scoring.func import HarmonicFunc
    from pyrosetta.rosetta.core.id import AtomID

    id1 = AtomID(pose.residue(atom1_res).atom_index(atom1_name), atom1_res)
    id2 = AtomID(pose.residue(atom2_res).atom_index(atom2_name), atom2_res)
    func = HarmonicFunc(target_dist, stddev)
    cst = AtomPairConstraint(id1, id2, func)
    pose.add_constraint(cst)
    return pose


def get_constraint_violation(pose, scorefxn):
    scorefxn(pose)
    e = pose.energies().total_energies()
    total = 0.0
    for st in (ScoreType.atom_pair_constraint,
               ScoreType.angle_constraint,
               ScoreType.dihedral_constraint):
        total += e[st] * scorefxn.get_weight(st)
    return total


def load_pose_with_ligand(pdb_path, params_files):
    from pyrosetta.rosetta.core.import_pose import pose_from_file
    res_set = pyrosetta.generate_nonstandard_residue_set(
        pyrosetta.Pose(), params_files
    )
    pose = pyrosetta.Pose()
    pose_from_file(pose, res_set, pdb_path)
    return pose


def simple_ligand_dock(pose, ligand_resnum, pocket_center_res, scorefxn,
                        n_trials=200, radius=6.0):
    from pyrosetta.rosetta.protocols.rigid import RigidBodyPerturbMover
    from pyrosetta.rosetta.core.moves import MonteCarlo

    best_pose = pose.clone()
    best_score = scorefxn(best_pose)
    mc = MonteCarlo(best_pose, scorefxn, 0.6)

    perturb = RigidBodyPerturbMover(ligand_resnum, 3.0, 8.0)

    for _ in range(n_trials):
        trial = best_pose.clone()
        perturb.apply(trial)
        repack_around(trial, scorefxn, [ligand_resnum, pocket_center_res], radius=radius)
        score = scorefxn(trial)
        if mc.boltzmann(score):
            best_pose = trial
            best_score = score

    return {"pose": best_pose, "binding_score": best_score}


def full_energy_diagnosis(pose, scorefxn):
    scorefxn(pose)
    e = pose.energies().total_energies()
    report = {"total": scorefxn(pose)}

    key_terms = ['fa_atr','fa_rep','fa_sol','fa_elec',
                 'hbond_sr_bb','hbond_lr_bb','hbond_bb_sc','hbond_sc',
                 'fa_dun','rama_prepro']
    for t in key_terms:
        st = getattr(ScoreType, t)
        report[t] = e[st] * scorefxn.get_weight(st)

    worst_i, worst_e = -1, -999
    per_residue = []
    for i in range(1, pose.total_residue() + 1):
        ev = pose.energies().residue_total_energy(i)
        per_residue.append({"resnum": i, "resname": pose.residue(i).name3(), "energy": ev})
        if ev > worst_e:
            worst_e, worst_i = ev, i

    report["worst_residue"] = {"resnum": worst_i, "energy": worst_e,
                                 "resname": pose.residue(worst_i).name3()}
    report["clash_warning"] = report["fa_rep"] > 20
    report["rama_warning"] = report["rama_prepro"] > 15
    report["per_residue"] = per_residue
    return report


def ensure_outdir(path="./pyrosetta_out"):
    os.makedirs(path, exist_ok=True)
    return path


def save_json(data, path):
    def _clean(o):
        if isinstance(o, dict):
            return {k: _clean(v) for k, v in o.items() if k != "pose" and k != "poses"}
        if isinstance(o, list):
            return [_clean(x) for x in o]
        return o
    with open(path, "w") as f:
        json.dump(_clean(data), f, indent=2)
