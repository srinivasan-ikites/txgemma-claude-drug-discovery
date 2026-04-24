# TxGemma Task Reference

## How to use this file
Each task has a name, a pattern type, and the input placeholders you need to fill in.
Claude should pick the right task based on the user's question, then use predict.py to run it.

---

## Pattern 1: Single Drug Input → Classification (Yes/No)
**Input:** One `{Drug SMILES}` string
**Output:** (A) or (B) — a classification answer

### Safety & Toxicity
| Task Name | What it predicts |
|-----------|-----------------|
| ClinTox | Will this drug fail clinical trials due to toxicity? |
| AMES | Is this drug mutagenic (can it damage DNA)? |
| DILI | Does this drug cause liver injury? |
| hERG | Does this drug block heart ion channels (cardiac risk)? |
| hERG_Karim | Heart channel blocking (alternate dataset) |
| herg_central | Heart channel blocking (central dataset) |
| Carcinogens_Lagunin | Is this drug a carcinogen (cancer-causing)? |
| LD50_Zhu | What is the lethal dose of this drug? |
| Skin_Reaction | Does this drug cause skin reactions? |

### Absorption & Permeability
| Task Name | What it predicts |
|-----------|-----------------|
| BBB_Martins | Can this drug cross the blood-brain barrier? |
| Bioavailability_Ma | Is this drug bioavailable (absorbed by the body)? |
| Caco2_Wang | How well is this drug absorbed in the intestine? |
| HIA_Hou | Is this drug absorbed in the human intestine? |
| PAMPA_NCATS | Can this drug pass through cell membranes? |
| Pgp_Broccatelli | Is this drug pumped out by P-glycoprotein (drug resistance)? |
| Solubility_AqSolDB | How soluble is this drug in water? |
| Lipophilicity_AstraZeneca | How fat-soluble is this drug? |

### Metabolism (how the body processes the drug)
| Task Name | What it predicts |
|-----------|-----------------|
| CYP1A2_Veith | Does this drug inhibit CYP1A2 enzyme? |
| CYP2C9_Veith | Does this drug inhibit CYP2C9 enzyme? |
| CYP2C19_Veith | Does this drug inhibit CYP2C19 enzyme? |
| CYP2D6_Veith | Does this drug inhibit CYP2D6 enzyme? |
| CYP3A4_Veith | Does this drug inhibit CYP3A4 enzyme? |
| CYP2C9_Substrate_CarbonMangels | Is this drug processed by CYP2C9? |
| CYP2D6_Substrate_CarbonMangels | Is this drug processed by CYP2D6? |
| CYP3A4_Substrate_CarbonMangels | Is this drug processed by CYP3A4? |

### Clearance & Distribution
| Task Name | What it predicts |
|-----------|-----------------|
| Clearance_Hepatocyte_AZ | How fast does the liver clear this drug? |
| Clearance_Microsome_AZ | How fast do microsomes clear this drug? |
| Half_Life_Obach | What is the half-life of this drug? |
| PPBR_AZ | How much of this drug binds to blood proteins? |
| VDss_Lombardo | How widely does this drug distribute in the body? |

### Antiviral Activity
| Task Name | What it predicts |
|-----------|-----------------|
| HIV | Is this drug active against HIV? |
| SARSCOV2_3CLPro_Diamond | Is this drug active against SARS-CoV-2 protease? |
| SARSCoV2_Vitro_Touret | Is this drug active against SARS-CoV-2 in lab tests? |

### Ion Channel & Receptor Activity
| Task Name | What it predicts |
|-----------|-----------------|
| cav3_t_type_calcium_channels_butkiewicz | Active against T-type calcium channels? |
| choline_transporter_butkiewicz | Active against choline transporter? |
| kcnq2_potassium_channel_butkiewicz | Active against KCNQ2 potassium channel? |
| m1_muscarinic_receptor_agonists_butkiewicz | Is this an M1 receptor agonist? |
| m1_muscarinic_receptor_antagonists_butkiewicz | Is this an M1 receptor antagonist? |
| orexin1_receptor_butkiewicz | Active against Orexin-1 receptor? |
| potassium_ion_channel_kir2.1_butkiewicz | Active against Kir2.1 potassium channel? |
| serine_threonine_kinase_33_butkiewicz | Active against STK33 kinase? |
| tyrosyl_dna_phosphodiesterase_butkiewicz | Active against TDP1? |

### Chemical Reactions
| Task Name | What it predicts |
|-----------|-----------------|
| USPTO | Given a product, predict the reactants |

Input: `{Product SMILES}` (not Drug SMILES)

### CRISPR Guide Sequence Tasks
| Task Name | What it predicts |
|-----------|-----------------|
| Leenay_Avg_Deletion_Length | Average deletion length from this guide |
| Leenay_Avg_Insertion_Length | Average insertion length from this guide |
| Leenay_Fraction_Frameshifts | Fraction of frameshifts from this guide |
| Leenay_Fraction_Insertions | Fraction of insertions from this guide |
| Leenay_Indel_Diversity | Indel diversity from this guide |

Input: `{GuideSeq}` (not Drug SMILES)

**Note:** These CRISPR tasks are relevant to gene-editing workflows.

### ToxCast Tasks (detailed toxicology screening)
There are 300+ ToxCast tasks. They ALL follow Pattern 1 with `{Drug SMILES}` input.
They test specific biological pathways and cell responses. Key categories:
- **ATG_** prefix: Gene transcription factor activity
- **APR_HepG2_** prefix: Liver cell responses (cell cycle, mitochondria, stress)
- **APR_Hepat_** prefix: Hepatocyte (liver cell) responses
- **BSK_** prefix: Blood vessel and immune cell responses
- **NVS_GPCR_** prefix: Drug receptor binding
- **NVS_ENZ_** prefix: Enzyme inhibition
- **NVS_NR_** prefix: Nuclear receptor activity
- **TOX21_** prefix: High-throughput toxicity screening
- **Tanguay_ZF_** prefix: Zebrafish developmental toxicity

### Tox21 Tasks (high-throughput toxicity)
| Task Name | What it predicts |
|-----------|-----------------|
| Tox21_NR_AR | Androgen receptor activity |
| Tox21_NR_ER | Estrogen receptor activity |
| Tox21_NR_AhR | Aryl hydrocarbon receptor activity |
| Tox21_NR_Aromatase | Aromatase enzyme activity |
| Tox21_NR_PPAR_gamma | PPAR-gamma receptor activity |
| Tox21_SR_ARE | Antioxidant response element activity |
| Tox21_SR_ATAD5 | DNA damage response |
| Tox21_SR_HSE | Heat shock response |
| Tox21_SR_MMP | Mitochondrial membrane potential |
| Tox21_SR_p53 | p53 tumor suppressor activity |

---

## Pattern 2: Two Inputs → Score or Classification
**Output:** A number (binding score) or (A)/(B) classification

### Drug-Protein Binding
| Task Name | What it predicts | Inputs |
|-----------|-----------------|--------|
| BindingDB_kd | Binding affinity (dissociation constant) | `{Drug SMILES}` + `{Target amino acid sequence}` |
| BindingDB_ki | Binding affinity (inhibition constant) | `{Drug SMILES}` + `{Target amino acid sequence}` |
| BindingDB_ic50 | Half-maximal inhibitory concentration | `{Drug SMILES}` + `{Target amino acid sequence}` |
| BindingDB_Patent | Binding from patent data | `{Drug SMILES}` + `{Target amino acid sequence}` |
| DAVIS | Drug-target binding (kinase dataset) | `{Drug SMILES}` + `{Target amino acid sequence}` |
| KIBA | Drug-target binding (kinase + inhibitor) | `{Drug SMILES}` + `{Target amino acid sequence}` |

### Protein-Protein Interaction
| Task Name | What it predicts | Inputs |
|-----------|-----------------|--------|
| HuRI | Do these two proteins interact? | `{Protein1 amino acid sequence}` + `{Protein2 amino acid sequence}` |

### Immune System (MHC binding)
| Task Name | What it predicts | Inputs |
|-----------|-----------------|--------|
| MHC1_IEDB_IMGT_Nielsen | MHC class I binding | `{Possible MHC pseudosequences}` + `{Peptide amino acid sequence}` |
| MHC2_IEDB_Jensen | MHC class II binding | `{Possible MHC pseudosequences}` + `{Peptide amino acid sequence}` |

### Antibody Properties
| Task Name | What it predicts | Inputs |
|-----------|-----------------|--------|
| SAbDab_Chen | Antibody binding prediction | `{Antibody light chain sequence}` + `{Antibody heavy chain sequence}` |
| TAP_CDR_Length | Antibody CDR length | `{Antibody light chain sequence}` + `{Antibody heavy chain sequence}` |
| TAP_PNC | Antibody net charge | `{Antibody light chain sequence}` + `{Antibody heavy chain sequence}` |
| TAP_PPC | Antibody positive patches | `{Antibody light chain sequence}` + `{Antibody heavy chain sequence}` |
| TAP_PSH | Antibody hydrophobicity | `{Antibody light chain sequence}` + `{Antibody heavy chain sequence}` |
| TAP_SFvCSP | Antibody charge symmetry | `{Antibody light chain sequence}` + `{Antibody heavy chain sequence}` |

### Other Two-Input Tasks
| Task Name | What it predicts | Inputs |
|-----------|-----------------|--------|
| miRTarBase | miRNA-target interaction | `{Target amino acid sequence}` + `{miRNA sequence}` |
| weber | TCR-epitope binding | `{TCR amino acid sequence}` + `{Epitope amino acid sequence}` |

---

## Pattern 3: Three Inputs
**These require three separate inputs**

### Drug Combination Synergy
| Task Name | What it predicts | Inputs |
|-----------|-----------------|--------|
| DrugComb_Bliss | Drug combination synergy (Bliss model) | `{Drug1 SMILES}` + `{Drug2 SMILES}` + `{Cell line description}` |
| DrugComb_CSS | Drug combination synergy (CSS) | `{Drug1 SMILES}` + `{Drug2 SMILES}` + `{Cell line description}` |
| DrugComb_HSA | Drug combination synergy (HSA) | `{Drug1 SMILES}` + `{Drug2 SMILES}` + `{Cell line description}` |
| DrugComb_Loewe | Drug combination synergy (Loewe) | `{Drug1 SMILES}` + `{Drug2 SMILES}` + `{Cell line description}` |
| DrugComb_ZIP | Drug combination synergy (ZIP) | `{Drug1 SMILES}` + `{Drug2 SMILES}` + `{Cell line description}` |
| OncoPolyPharmacology | Cancer drug combination effect | `{Drug1 SMILES}` + `{Drug2 SMILES}` + `{Cell line description}` |

### Chemical Reactions
| Task Name | What it predicts | Inputs |
|-----------|-----------------|--------|
| Buchwald_Hartwig | Reaction yield prediction | `{Reactant SMILES}` + `{Catalyst SMILES}` + `{Product SMILES}` |
| USPTO_Yields | Reaction yield prediction | `{Reactant SMILES}` + `{Catalyst SMILES}` + `{Product SMILES}` |

### Antibody Binding
| Task Name | What it predicts | Inputs |
|-----------|-----------------|--------|
| Protein_SAbDab | Antibody-antigen binding | `{Antigen sequence}` + `{Antibody light chain sequence}` + `{Antibody heavy chain sequence}` |

---

## Most Relevant Tasks for Inherited Retinal Disease (IRD) Research

For inherited retinal disease drug discovery, prioritize these tasks:

1. **BindingDB_kd** — Does a candidate drug bind to the target protein (CERKL)?
2. **ClinTox** — Is the candidate drug clinically toxic?
3. **AMES** — Is it mutagenic?
4. **DILI** — Does it cause liver damage?
5. **hERG** — Does it affect heart channels?
6. **BBB_Martins** — Can it cross the blood-brain barrier?
7. **Solubility_AqSolDB** — Is it soluble enough to be delivered?
8. **Bioavailability_Ma** — Will the body absorb it?
9. **Leenay_* tasks** — CRISPR guide sequence analysis (for his gene editing work)
10. **DrugComb_* tasks** — Testing drug combinations