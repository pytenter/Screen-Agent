# Screen-Agent technical report

**Screen-Agent: A User-Controlled Android Task Assistant Designed for Older Adults**  
Hanlin Chen, Ziyi Pan, Weijun Ye and Zichao Yang

## Build or edit the paper

Upload this ZIP as a new Overleaf project. Select `main.tex` as the main file and compile with pdfLaTeX. Locally, run either `tectonic main.tex` or `latexmk -pdf main.tex` from this directory. All figure PDFs, the bibliography and the style files are included. This edition was compiled with Tectonic. It has nine pages of main text and declarations, followed by ten pages of references and appendices.

All manuscript text, the bibliography entries, tables, captions and appendices are in `main.tex`. Use the editor outline or search for `Section 1 |`, `References |`, or `Appendix A |`. Edit references directly as `\bibitem` entries in the References block. Cite their keys with `\citep` or `\citet`. The style and bibliography files come from the [official ICLR 2026 distribution](https://github.com/ICLR/Master-Template/raw/master/iclr2026.zip).

## Figures

The thirteen main figures and ten appendix figures in `figures/` are ready to print. See [the figure-source guide](figure-source/README.md) for the editable scripts, sanitized source crops and rendering commands.

Figures 4 and 5 cover the default visual helper and the optional cross-task experience library at [Screen-Agent revision 0adb853](https://github.com/yzcchally/Screen-Agent/tree/0adb853356d291ce099c5bfc77b0983943e4c7f5). Appendix F documents the inputs for the visual replay and shows two entries from the team presentation. The experiments in Section 5 use the earlier revision identified below.

## Repeat the backend checks

Use a local [Screen-Agent checkout](https://github.com/yzcchally/Screen-Agent/tree/79d8eefb466146cfc3db8b11522ce8bcfa5b5b24) that contains the audited commit. In a disposable CPython 3.12 environment run:

```sh
python -m pip install -r checks/requirements-lock.txt
python -B checks/offline_checks.py /path/to/Screen-Agent
```

The script extracts the pinned source to temporary storage and uses fixed replies and synthetic screens. `checks/results.txt` contains the ten outcomes. Recorded device observations are documented separately in the report.


## Appendix data and verification

Appendix C adds independent Amap screenshots and a sender-side chat detail from the team video. Appendix D gives the ten test IDs and assertions, with the additional run log in `checks/appendix-rerun.txt`. Appendix E presents a controlled response map from 36 graph invocations. Reproduce the underlying rows in the same isolated CPython environment:

```sh
python -B checks/guard_probe.py /path/to/Screen-Agent probe.json
```

The reference rows are in `checks/guard_probe.json`. The inputs are constructed histories and scripted replies. Run times and graph outcomes do not estimate device speed or user task success.

Appendices G–J occupy pages 16–19. They trace the QR result and recipient across backend turns, illustrate control after a pause, measure where the close-button helper redirects a proposed tap, and follow persisted counts in the optional experience library. The QR replay, coordinate sweep and experience replay are supplementary probes, separate from the ten evaluation checks.

For the QR replay use the locked environment above and a Git clone containing commit `79d8eef`. For the experience replay use Python 3.10 or later with a Git clone containing commit `0adb853`. Each probe extracts the pinned code into temporary storage.

```sh
python -B checks/qr_trace.py /path/to/Screen-Agent qr-output.json
python -B checks/experience_probe.py /path/to/Screen-Agent experience-output.json
```

Compare the results with `checks/qr_trace.json` and `checks/experience_probe.json`. The coordinate sweep is archived in `checks/target-replay.json`. Its command and the sources of the four illustrations are in [the figure guide](figure-source/README.md).
