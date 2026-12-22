# Optical SpectroMeter Simulator

[Open in browser](https://amirmoyousefvand.github.io/SpectroMeter-Simulator/?lang=en) · [Windows releases](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/releases) · [فارسی](README-fa.md) · [Release guide](RELEASE_NOTES.md)

A virtual goniometer for optical spectroscopy with interchangeable grating and prism. Use two vernier scales, align the collimator and telescope, measure emission angles and infer optical quantities from your observations.

![Browser workbench screenshot](docs/web-en.png)

Desktop preview · [PNG](docs/preview.png)

- [Start using the laboratory](#start-using-the-laboratory)
- [Capabilities](#capabilities)
- [How the model works](#how-the-model-works)
- [Suggested lab procedure](#suggested-lab-procedure)
- [Source and build](#source-and-build)
- [License and assets](#license-and-assets)
- [Contributors](#contributors)
- [Support and repository](#support-and-repository)

## Start using the laboratory

### Browser

The static site runs directly in a current browser with no installation. It adapts to phones, tablets and desktops in portrait and landscape. Use the language control for Persian RTL or English LTR. Drag the marked schematic controls by touch or mouse, or use the corresponding keyboard and numeric inputs.



For development or offline review, run `python -m http.server 8000 --directory docs` · [localhost:8000](http://localhost:8000/)


### Windows

Download [`SpectroMeter_Simulator.exe`](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/releases/download/v1.2.0/SpectroMeter_Simulator.exe) · [v1.2.0](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/releases/tag/v1.2.0)

Run the downloaded EXE on 64-bit Windows. The portable build includes its runtime.

## Capabilities
| Area | Windows application |
| --- | --- |
| Apparatus | Goniometer, optical table, collimator, telescope, two opposite verniers, fine angular steps, coarse/fine movement and optical alignment controls |
| Sources | Mercury, sodium D doublet, hydrogen Balmer lines, helium, neon, white light, monochromatic laser and custom spectral lines |
| Geometry and optics | Grating groove density and ratio, beam/slit widths, incidence angle, prism dispersion, focus, table tilt and systematic eccentricity or alignment effects |
| Seven tabs | Eyepiece, spectral profile, dual verniers, 2D apparatus, 3D apparatus, measurements/calculations, and illustrated guide |
| Measurements | Angular readings to one arcminute, dispersion, missing orders, resolving power and wavelength estimation; Balmer measurements can be used to infer the hydrogen Rydberg constant |
| Classroom and export | Unknown-element identification, darkroom presentation, CSV with UTF‑8 BOM and editable DOCX equations |

**Browser workbench.** Use visible lines from sodium, mercury, hydrogen and helium or sampled white light. The graduated goniometer shows the lamp, collimator, grating or prism, color-coded rays and both vernier positions. Rotate the telescope, lock it and adjust the tangent screw. The entrance slit, focus and two table tilts change the live eyepiece. Measure angles, record spectra and export CSV. MathJax renders the grating, resolution and prism equations locally. The extended desktop error model, unknown source challenge and DOCX reporting are available on Windows.

![Interactive apparatus](docs/web-apparatus-en.png)




## How the model works

For groove period $d$, incidence $	heta_i$, and order $m$, $\sin	heta_m = \sin	heta_i+m\lambda/d$. Angles are measured from the grating normal. If the sine is outside $[-1,1]$, that order does not propagate. A finite opening $a$ yields a single-groove envelope, so an order vanishes when $ma/d$ is a nonzero integer. At a propagating order the angular dispersion magnitude is $|m|/(d\cos	heta_m)$. Ideal resolving power is $|m|N$ for $N$ illuminated grooves. Entrance slit and focus also affect measured peak width.

For a prism in air the model uses Snell’s law at the entry and exit surfaces and a Cauchy law $n(\lambda)=A+B/\lambda^2$. For symmetric minimum deviation the geometry gives $n=\sin[(A_p+D_\min)/2]/\sin(A_p/2)$. In classroom measurements the difference of reciprocal squared quantum numbers controls the hydrogen Balmer wavelengths.

The desktop reports the vernier reading as the main-circle reading plus the aligned vernier division. It handles the 0°/360° boundary when averaging opposite measurements. Subtract the direct-beam reference before comparing positive and negative orders. Residual differences can come from eccentricity, table tilt or collimator defocus. In the hydrogen experiment fit $1/\lambda$ against $1/2^2-1/n_u^2$ to estimate $R_H$, where $n_u$ is the upper level of a Balmer line. Use consistent length units for wavelength and the reciprocal spacing.

[Diffraction gratings](https://openstax.org/books/university-physics-volume-3/pages/4-4-diffraction-gratings) · [NIST Atomic Spectra Database](https://physics.nist.gov/asd)
[Extended Persian technical reference](README.fa.md)

## Suggested lab procedure

Focus the collimator and set a reference angle on the direct beam. Choose a source, identify matching first-order lines, and record their angles. Where possible compare both sides and both verniers on Windows. Use the grating equation to infer wavelengths. Repeat with a different grating or prism and compare angular separations.

## Source and build

`physics/` holds diffraction, Cauchy/Snell prism calculations, source lines and instrument errors. `ui/` contains the workbench and views, and `utils/` handles locale and publication-ready exports. The static site uses its own reduced browser model under `docs/web-assets/`.

Use Python 3.11 with Tk available. These commands install the listed dependencies in a local virtual environment:

```powershell
git clone https://github.com/AmirMoYousefVand/SpectroMeter-Simulator.git
cd SpectroMeter-Simulator
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
.venv\Scripts\python test_spectrometer.py
```

To rebuild the Windows executable:

```powershell
.venv\Scripts\python -m pip install pyinstaller
.venv\Scripts\python -m PyInstaller --noconfirm spectrometer.spec
```

Output files are placed under `dist/`.


## License and assets

The application code is distributed under the [MIT License](LICENSE). Vazirmatn and Space Grotesk are distributed under the SIL Open Font License 1.1. Browser dependencies retain their notices under `docs/web-assets/`.

## Contributors

- **Amir Mohammad Yousefvand** — project author and maintainer.
- **OpenAI Codex** — web implementation, documentation and verification assistance.

## Support and repository

Use [GitHub Issues](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/issues) to provide reproduction steps, locale, OS/browser version, viewport size and expected behavior. [Project repository](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator)
