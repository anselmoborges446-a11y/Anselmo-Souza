from pathlib import Path
import numpy as np
import spekpy as sp

# Parametros informados
KVP = 28.0
MAS = 30.0
Z_CM = 63.6
TARGET = "Mo"
ANODE_ANGLE_DEG = 15.0
ENERGY_BIN_KEV = 0.1
PHYSICS_MODEL = "casim"
MU_DATA_SOURCE = "pene"  # conjunto Penelope no SpekPy

# Modelo do tubo e filtracao adicional
spek = sp.Spek(
    kvp=KVP,
    th=ANODE_ANGLE_DEG,
    dk=ENERGY_BIN_KEV,
    physics=PHYSICS_MODEL,
    mu_data_source=MU_DATA_SOURCE,
    targ=TARGET,
    z=Z_CM,
    mas=MAS,
)
spek.filter("Mo", 0.03)
spek.filter("Rh", 0.03)

# Fluencia diferencial total para 30 mAs e normalizacao por mAs.
energy_keV, fluence_total = spek.get_spectrum(edges=False, flu=True, diff=True)
fluence_per_mAs = fluence_total / MAS

out_file = Path("/home/ubuntu/spectrum_Mo_anode15_Mo0.03mm_Rh0.03mm_28kVp_dk0.1_z63.6cm.txt")
with out_file.open("w", encoding="utf-8", newline="") as f:
    f.write("# Generated with SpekPy 2.5.4\n")
    f.write("# Target: Mo; filters: Mo 0.03 mm + Rh 0.03 mm\n")
    f.write("# Tube voltage: 28 kVp; tube load: 30 mAs; z: 63.6 cm\n")
    f.write("# Anode angle: 15 deg; energy bin: 0.1 keV; physics: casim; attenuation data: pene (Penelope)\n")
    f.write("# Values normalized per mAs\n")
    f.write("# Energy_keV\tFluence_photons_cm2_mAs_keV\n")
    for e, phi in zip(energy_keV, fluence_per_mAs):
        f.write(f"{e:.6f}\t{phi:.12e}\n")

# GATE: /gps/hist/point usa MeV e bordas de bin.
gate_file = Path("/home/ubuntu/spectrum_Mo_anode15_Mo0.03mm_Rh0.03mm_28kVp_dk0.1_z63.6cm_GATE.txt")
cmd = "/gate/source/mybeam/gps/hist/point"
with gate_file.open("w", encoding="utf-8", newline="") as f:
    f.write("# GATE GPS histogram; energies in MeV; first line is the lower edge\n")
    f.write(f"{cmd} {(energy_keV[0] - ENERGY_BIN_KEV/2)/1000:.7f} 0.0\n")
    for e, phi in zip(energy_keV, fluence_per_mAs):
        f.write(f"{cmd} {(e + ENERGY_BIN_KEV/2)/1000:.7f} {phi:.12e}\n")

print(f"TXT: {out_file} ({len(energy_keV)} data rows)")
print(f"GATE: {gate_file} ({len(energy_keV)+1} histogram lines)")
print(f"Total fluence at 30 mAs: {fluence_total.sum() * ENERGY_BIN_KEV:.12e} photons/cm^2")
print(f"Integrated fluence per mAs: {fluence_per_mAs.sum() * ENERGY_BIN_KEV:.12e} photons/cm^2/mAs")
print(spek.summarize())
