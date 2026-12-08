# Adaptive Neurostimulation Simulator

**Expo-sciences 2027 · Conception (Engineering Design)**  
**Author:** SiHan Zhang  
**Original project title:** *Conception d’un système adaptatif pour améliorer la précision de la stimulation bioélectrique des neurones*  
**Subtitle:** *De l’anguille électrique à la neurostimulation intelligente*

## Overview

Inspired by the electrical signals of the nervous system and the electric eel, this educational Python project investigates how an adaptive search algorithm can improve the targeting and search efficiency of simulated electrical neurostimulation.

Deep brain stimulation (DBS) can help manage symptoms in selected patients with neurological disorders. Selecting stimulation settings involves balancing beneficial effects and unwanted activation. This project explores a simplified computational analogy of that challenge, not a clinical treatment system.

## Research question and hypotheses

Can a system automatically select a stimulation position and intensity to activate enough targeted neurons while limiting non-targeted activation?

- **H1 — Adaptive intensity:** Binary search can reduce the number of intensity evaluations compared with exhaustive search at the same position.
- **H2 — Adaptive position and intensity:** Searching multiple candidate positions can improve selectivity and success rates compared with a single fixed position.

## Features

- Interactive French-language Tkinter desktop interface.
- 100 virtual neurons: 50 targeted (yellow) and 50 non-targeted (red).
- Three candidate stimulation points, P1, P2 and P3.
- Reproducible neuron populations generated from integer random seeds.
- Animated neuron activation and search history for experiments A–D.
- Selectable fixed reference point for A and B; C and D always compare all three points.
- Batch validation on 1,000 populations and CSV export.

## Experimental design

| Experiment | Position strategy | Intensity search | Evaluations |
| --- | --- | --- | ---: |
| A | One user-selected point | Exhaustive search | 21 |
| B | Same point as A | Binary search | Approximately 5 |
| C | All three points | Exhaustive search at each point | 63 |
| D | All three points | Binary search separately at each point | Approximately 15 |
| E | 1,000 shared populations | Comparative validation of A–D | Varies |

A versus B and C versus D isolate the effect of the search method. A versus C and B versus D isolate the effect of allowing multiple candidate positions. C provides an exhaustive reference against which D can be evaluated.

## Mathematical model

The model uses a 10 × 10 grid. Candidate points are P1 = (1, 4), P2 = (4, 4), and P3 = (8, 4). Each neuron receives an integer activation threshold randomly drawn from 40 to 80. Target neurons are selected by ranking the grid cells using `abs(x - c) + 3u`, where `c` is randomly chosen from 2, 4, and 7, and `u` is a random number in [0, 1). The first 50 cells in the ranking are targeted.

The code uses an intensity scale from 0 to 100 in increments of 5. These quantities have no clinical units.

| Quantity | Formula |
| --- | --- |
| Manhattan distance | `d = abs(x - xe) + abs(y - ye)` |
| Received signal | `Ir = max(0, I - 5*d)` |
| Activation | `Ir >= threshold` |
| Target activation (%) | `Tc = 100 * activated_targets / 50` |
| Non-target activation (%) | `Tnc = 100 * activated_non_targets / 50` |
| Success | `Tc >= 80 and Tnc <= 75` |
| Binary search midpoint | `m = (lo + hi) // 2` |

Binary search begins with intensity indices 0–20. If target activation is below 80%, the lower bound becomes `m + 1`; otherwise the upper bound becomes `m`. The final intensity is evaluated once more. If the target cannot be reached, the maximum intensity is returned as a candidate, not as a guaranteed success.

Candidates are ranked lexicographically using:

```python
(max(0, 80 - Tc), max(0, Tnc - 75), Tnc, -Tc, intensity, point_index)
```

This prioritizes meeting the target activation requirement, then the non-target limit, then reducing non-target activation. Binary search exploits monotonic target activation in this particular model. It does not guarantee identical results to exhaustive optimization in every case.

## Installation and usage

### Requirements

- Python 3 with Tkinter for the graphical interface.
- No third-party Python packages are required for V2.
- The command-line validation mode does not require a graphical display.

Keep `README.md` and `SiHan_Neurostimulation_FINAL_V2.py` in the same project directory.

### Run the desktop application

Open a terminal in the project directory:

```bash
python SiHan_Neurostimulation_FINAL_V2.py
```

On systems where Python is invoked with `python3`, substitute that command. If Tkinter is missing, install the Tkinter package provided by your operating system or Python distribution.

In the interface:

1. Enter a population seed (default: 42).
2. Choose the fixed reference point (`Point fixe A/B`).
3. Set the intensity and click **Afficher** to inspect activation manually.
4. Run experiments A, B, C or D to observe the search animation.
5. Run **E · 1000 simulations** to compare all four methods.
6. Use **Exporter CSV** to save the validation results.

### Run headless validation

```bash
python SiHan_Neurostimulation_FINAL_V2.py --test --point 2
```

The `--point` argument accepts `1`, `2`, or `3` and changes only the fixed reference point used by A and B. Batch validation uses population seeds 0–999 and writes `resultats_neuro_P2.csv` for the command above. The CSV labels experiment C as `Exhaustif` and lists results in A, B, D, C order. Re-running with the same point overwrites that CSV in the working directory.

## Reproducible results

The following results were verified by executing V2 with `--test --point 2`.

### Example: population 42

| Method | Selected point | Intensity (0–100) | Targeted activation | Non-targeted activation |
| --- | --- | ---: | ---: | ---: |
| A | P2 | 100 | 72% | 82% |
| B | P2 | 100 | 72% | 82% |
| C | P3 | 100 | 82% | 46% |
| D | P3 | 100 | 82% | 46% |

### Validation: 1,000 populations, P2 reference

| Method | Mean targeted activation | Mean non-targeted activation | Success rate | Mean evaluations |
| --- | ---: | ---: | ---: | ---: |
| A | 82.654% | 71.330% | 54.2% | 21 |
| B | 82.644% | 71.352% | 54.2% | 5.003 |
| C | 83.944% | 44.360% | 97.9% | 63 |
| D | 83.928% | 44.360% | 97.9% | 15.003 |

Compared with C, D reduces search evaluations by approximately **76.19%**. Compared with A at P2, D increases the simulated success rate by **43.7 percentage points**. These results support the hypotheses within the assumptions of this model; they are not clinical outcomes. The evaluation counts describe each algorithm's search trace, not the total computational work of the current comparison harness, which calculates multiple strategies together.

## Cloud execution

### Google Colab / Google Cloud

The batch computation can run without a desktop display. In Google Colab, upload the Python file and run:

```python
!python SiHan_Neurostimulation_FINAL_V2.py --test --point 2
```

The Tkinter desktop interface cannot be displayed directly as a normal Colab web interface. A Google Cloud virtual machine can run the desktop version if a graphical environment is configured.

### GitHub / Streamlit Community Cloud

This V2 script is a Tkinter desktop application, not a Streamlit application. A browser version would require a separate Streamlit entry point (such as `app.py`) that reuses the model functions, plus a `requirements.txt` containing its web dependencies. Upload those files to a GitHub repository and select the Streamlit entry point when deploying.

A Streamlit implementation and public deployment URL are not included in this V2 release. Keep the desktop version available as an offline demonstration.

## Project structure

```text
project/
├── README.md
├── SiHan_Neurostimulation_FINAL_V2.py
└── resultats_neuro_P2.csv    # generated by batch validation
```

## Limitations and future work

- The neurons, thresholds and stimulation points are synthetic; no patient data or biological experiments are used.
- Manhattan distance and linear attenuation are simplified modelling assumptions, not a validated model of electric fields in brain tissue.
- The 80% and 75% criteria are educational design choices, not clinical safety thresholds.
- Targeted neurons are spatially clustered by construction, which influences the benefit of selecting multiple positions.
- The current geometry has three fixed candidate coordinates; it does not optimize arbitrary electrode placement.
- Future work could test alternative spatial distributions, Euclidean distance, attenuation parameters, electrode geometries and optimization criteria, and compare results against validated scientific models.
- The program is for educational research only. It must not be used to select or adjust real medical stimulation settings.

## Acknowledgements

The project was inspired by learning about the nervous system and observing an electric eel at a Hydro-Québec science museum. Python development was assisted by artificial intelligence, as disclosed in the project presentation.

## License

No software license has been specified. The repository owner should select a license before granting reuse or redistribution permissions.

