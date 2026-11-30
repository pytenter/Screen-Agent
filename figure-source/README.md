# Editing the report figures

The seven task timelines use a common layout. Their raster panels come from the team video and include English captions and timestamps. The intervention figure combines a supplied still and two video crops from separate cases. Identifying details have been masked or cropped in the source assets.

To regenerate the figure PDFs from the report root:

```sh
python -m pip install reportlab Pillow
python figure-source/video-sequences/render.py
python figure-source/render_related.py figures/related.pdf
python figure-source/render_stack.py figures/stack.pdf
python figure-source/render.py
python figure-source/recovery/render.py --output-dir figures
python figure-source/navigation-states/render.py --output-dir figures
python figure-source/revised-share/render.py --output-dir figures
python figure-source/render_guard_probe.py checks/guard_probe.json figures/guard-probe.pdf
```

| Paper figure | PDF | Editable component |
| --- | --- | --- |
| 1. Navigation | navigation-sequence.pdf | video-sequences/render.py |
| 2. Related work | related.pdf | render_related.py |
| 3. Technology stack | stack.pdf | render_stack.py |
| 4. Runtime loop | turn-loop.pdf | render_turn_loop.py |
| 5. Revised course share | course-sequence.pdf | video-sequences/render.py |
| 6. QR to email | email-sequence.pdf | video-sequences/render.py |
| 7. Ending the Wi-Fi task | wifi-sequence.pdf | video-sequences/render.py |
| 8. Reviewing a saved task | history-sequence.pdf | video-sequences/render.py |
| 9. Ask, hand over or stop | interventions.pdf | render.py |
| 10. Payment handover | payment-sequence.pdf | video-sequences/render.py |
| 11. QR warning and refusal | risk-sequence.pdf | video-sequences/render.py |
| 12. Recovery evidence (appendix) | recovery-detail.pdf | recovery/render.py |
| 13. Independent navigation views | navigation-states.pdf | navigation-states/render.py |
| 14. Amended share and sender-side conversation | revised-share-detail.pdf | revised-share/render.py |
| 15. Responses to repeated taps | guard-probe.pdf | render_guard_probe.py |

For the timeline timestamps and masking details see [the video-sequence notes](video-sequences/README.md). The related-work comparison is grounded in the publications and product documentation cited in Section 2, and the stack diagram records the configuration of the pinned checkout. To rebuild the execution loop on its own, run `python figure-source/render_turn_loop.py figures/turn-loop.pdf`. The combined renderer also produces the intervention figure.


Figures 2–4 use vector icons, selectable labels and embedded Liberation Sans. Font files and their license are in `fonts/`. The lower half of Figure 2 uses crops from the team recording. The revision and sender-side conversation appear at 01:07.0 and 01:25.0, and the Bilibili lesson appears at 01:11.5. The assets and timestamps are documented in [the revision notes](revised-share/README.md) and [the timeline notes](video-sequences/README.md).
