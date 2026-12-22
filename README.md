# Optical SpectroMeter Simulator

Operate a virtual spectrometer to measure diffraction angles, identify emission lines, and study prism dispersion.

[Windows download](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/releases/latest) · [Release notes](RELEASE_NOTES.md) · [فارسی](#راهنمای-فارسی) · [Issues](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/issues)

![Optical SpectroMeter Simulator desktop interface](docs/preview.png)

## Download and run

1. Get [`SpectroMeter_Simulator.exe`](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/releases/download/v1.2.0/SpectroMeter_Simulator.exe) from [Releases](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/releases/latest).
2. Run it on Windows x64. The standalone build includes its Python runtime.
3. Switch languages from the window header, or open it from the [CFU laboratory](https://github.com/AmirMoYousefVand/Virtual-Physics-Laboratory).

## Features

- **Optical workbench** · Adjust lamp, grating, slit, telescope, focus, and calibration controls alongside the live schematic.
- **Grating and prism modes** · Compare diffraction orders and prism dispersion using selectable emission sources.
- **Measurement and analysis** · Use the eyepiece, dual verniers, spectrum, and 3D view. Record angles and export CSV or Word reports.
- **Bilingual UI** · Switch between English and Persian while keeping the measurement and active experiment.

English and Persian are available in the app, with a mirrored layout for Persian.

## Run from source

Use Python 3.11 or later on Windows.

```powershell
python -m pip install -r requirements.txt
python main.py
python test_spectrometer.py
```

To generate the standalone executable, install PyInstaller and run `python -m PyInstaller --noconfirm spectrometer.spec`. The build output is in `dist/`.

## راهنمای فارسی

<div dir="rtl" lang="fa">

**شبیه‌ساز طیف‌سنج اپتیکی**

با طیف‌سنج مجازی زاویهٔ پراش را اندازه بگیرید، خطوط نشری را شناسایی کنید و پاشندگی منشور را بسنجید.

میز کار قابل تنظیم، توری پراش و منشور، چشمی، ورنیهٔ دوطرفه، نمای سه‌بعدی و خروجی CSV و Word.

فایل [`SpectroMeter_Simulator.exe`](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/releases/download/v1.2.0/SpectroMeter_Simulator.exe) را از Releases دریافت کنید و در ویندوز ۶۴ بیتی اجرا کنید. زبان از سربرگ برنامه تغییر می‌کند.

[راهنمای فارسی](README.fa.md)

کد برنامه تحت [مجوز MIT](LICENSE) منتشر شده است.

</div>

## License and credits

The application code is licensed under the [MIT License](LICENSE). The bundled fonts use the SIL Open Font License 1.1. See [Vazirmatn](assets/fonts/Vazirmatn-OFL.txt) and [Space Grotesk](assets/fonts/SpaceGrotesk-OFL.txt).


## Contributors and contact

Maintainer · **Amir Mohammad Yousefvand**, Farhangian University, Shahid Bahonar Campus, Arak.
Release engineering, interface refinements, verification and documentation assistance · **OpenAI Codex**.

Use [GitHub Issues](https://github.com/AmirMoYousefVand/SpectroMeter-Simulator/issues) for bugs, questions, and feedback.
