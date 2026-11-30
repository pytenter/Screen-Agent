# Editing the report figures

The seven task timelines use a common layout. Their raster panels come from the team video and include English captions and timestamps. The intervention figure combines a supplied still and two video crops from separate cases. Identifying details have been masked or cropped in the source assets.

To regenerate the figure PDFs from the report root:

```sh
python -m pip install reportlab Pillow
python figure-source/video-sequences/render.py
python figure-source/render_task_outcomes.py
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
| 4. List rows and popup targeting | screen-grounding.pdf | render_grounding.py and grounding/ |
| 5. Cross-task experience | experience-library.pdf | render_experience.py |
| 6. Revised course share | course-sequence.pdf | video-sequences/render.py |
| 7. QR to email | email-sequence.pdf | video-sequences/render.py |
| 8. Five recorded task outcomes | task-outcomes.pdf | render_task_outcomes.py |
| 9. Ending the Wi-Fi task | wifi-sequence.pdf | video-sequences/render.py |
| 10. Reviewing a saved task | history-sequence.pdf | video-sequences/render.py |
| 11. Ask, hand over or stop | interventions.pdf | render.py |
| 12. Payment handover | payment-sequence.pdf | video-sequences/render.py |
| 13. QR warning and refusal | risk-sequence.pdf | video-sequences/render.py |
| 14. Recovery evidence (appendix) | recovery-detail.pdf | recovery/render.py |
| 15. Independent navigation views | navigation-states.pdf | navigation-states/render.py |
| 16. Amended share and sender-side conversation | revised-share-detail.pdf | revised-share/render.py |
| 17. Responses to repeated taps | guard-probe.pdf | render_guard_probe.py |
| 18. Runtime loop at the evaluation revision | turn-loop.pdf | render_turn_loop.py |
| 19. Two entries from the experience library | experience-entries.pdf | experience-entries/render.py |
| 20. QR result and recipient across turns | qr-field-trace.pdf | render_qr_trace.py |
| 21. Continue, revise or end a paused task | control-paths.pdf | render_control_paths.py |
| 22. Proposed touches around a detected close button | target-replay.pdf | render_target_replay.py |
| 23. Cross-task retrieval and feedback | memory-replay.pdf | render_memory_replay.py |

Figure 8 uses seven original video crops from the timeline and revised-share assets. Each timestamp labels its source frame. The renderer specifies the crop bounds in source pixels and preserves the original masks.

For the timeline timestamps and masking details see [the video-sequence notes](video-sequences/README.md). The related-work comparison is grounded in the publications and product documentation cited in Section 2, and the stack diagram records the configuration of the pinned checkout. To rebuild the execution loop on its own, run `python figure-source/render_turn_loop.py figures/turn-loop.pdf`. The combined renderer also produces the intervention figure.


Figures 2, 3 and 18 use vector icons, selectable labels and embedded Liberation Sans. Font files and their license are in `fonts/`. The lower half of Figure 2 uses crops from the team recording. The revision and sender-side conversation appear at 01:07.0 and 01:25.0, and the Bilibili lesson appears at 01:11.5. The assets and timestamps are documented in [the revision notes](revised-share/README.md) and [the timeline notes](video-sequences/README.md).

## Figures added for revision 0adb853

From the report root, use a Screen-Agent checkout at commit 0adb853356d291ce099c5bfc77b0983943e4c7f5 to reproduce the visual preprocessing. The experience diagram and evidence strip use the figures' existing Python environment (Pillow and ReportLab).

```sh
python figure-source/render_grounding.py --code-root /path/to/Screen-Agent
python figure-source/render_experience.py figures/experience-library.pdf
python figure-source/experience-entries/render.py figures/experience-entries.pdf
```

- Slide 10 of the team presentation contains the 444 × 960 Android display-settings frame at 12.500 s of the embedded clip `ppt/media/media8.mp4`. The grounding script processes this supplied frame before cropping. The Bilibili share panel comes from slide 4, at 19.000 s of the embedded clip `ppt/media/media2.mp4`. The filmed display was rectified to 609 × 1,280 pixels. Only the source strip around the sheet is distributed. The generator retains its original coordinates on a blank canvas, yielding the same detected center as the full rectified frame. A proposed tap at (572, 970) was supplied offline. The helper detected the close button at (567, 927) and moved the tap to that point. The presentation itself contains neither these overlays nor a trace of the proposed tap.
- The experience diagram follows `backend/models/deepseek3/model.py` and `backend/models/deepseek3/experience.py` at the later revision. Retrieval is disabled in the shipped default adapter, `deepseek1`.
- The procedure and device-fact images were cropped from `ppt/media/image20.png` (slide 14, 928 × 763). Crop boxes in left, top, right, bottom order are (4, 193, 633, 212) and (4, 611, 528, 630). The counters and Chinese text are original. The English text translates each entry. The presentation does not identify the build that produced the image.

## Appendix illustrations on pages 16–19

Run the following from the report root with ReportLab and Pillow installed. For Figure 22, point the renderer at a checkout containing the visual helper from commit `0adb853`. The renderer verifies the helper's digest and writes both the figure and the coordinate data.

```sh
python -B figure-source/render_qr_trace.py
python -B figure-source/render_control_paths.py
python -B figure-source/render_target_replay.py --code-root /path/to/Screen-Agent
python -B figure-source/render_memory_replay.py checks/experience_probe.json figures/memory-replay.pdf
```

- Figure 20 reads `checks/qr_trace.json`. The recipient question is cropped from the independent still `assets/ask.png`. The composer is cropped from `video-sequences/assets/email-draft.png` (00:30.5). The recipient address used in the replay is synthetic.
- Figure 21 follows `ScreenAgentService.kt`, `MainActivity.kt`, `backend/api.py` and `backend/memory_store.py` at commit `79d8eef`. The pause button comes from `navigation-states/assets/compact.png`, the amended instruction from `revised-share/assets/revised-instruction.png` (01:07.0), and the Wi-Fi summary from `video-sequences/assets/wifi-summary.png` (02:15.0). The latter two images illustrate separate recorded tasks.
- Figure 22 uses the Bilibili strip documented under Figure 4. It supplies 36 taps at offsets from the detected center and three additional control inputs to the release helper. The input and returned coordinates are in `checks/target-replay.json`.
- Figure 23 reads `checks/experience_probe.json`. It shows three hand-written notes passed through the released store under lexical fallback. The bundled JSON identifies the seed notes and queries in Chinese. The archived counters come from rereading the persisted store after each operation.
