# Protein Synthesis · December 14, 2026

## Six-lesson navigation · December 14, 2026

[Production](https://dr-garcia-protein-synthesis.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-protein-synthesis) · [Release snapshot](https://6b2028cfc122148b95673891--dr-garcia-protein-synthesis.netlify.app/)

[Chapter 4 Metabolism](https://dr-garcia-chapter-4.netlify.app/) lists five lessons including [DNA Replication](https://dr-garcia-dna-replication.netlify.app/). [Cell Cycle](https://dr-garcia-cell-cycle.netlify.app/) belongs to Chapter 3. Each lesson header links to the other five lessons and the Chapter 4 home. The current page is marked.

The instructor portrait is 30% smaller in both dimensions in the footer (4.9 rem) and closing credits (161 pixels at 1080p). The earlier master and web video are backed up locally under `production/cache/credit-update`. Audio and subtitle stream contents, frame counts and timing were checked against the originals. The current master and upload ZIP stay local. The repository contains the 720p web video and source.

| Current file | Bytes | SHA-256 |
| --- | ---: | --- |
| `Video/Protein Synthesis.mp4` | 179,515,060 | `e121e4f8d2d8f888e9272dee0a522773c07a8a0082e77b79d678c68e2d80bab4` |
| `app/media/protein-synthesis.mp4` | 44,936,815 | `36940756f49c08939b58dd79d3031fd653197ef4b0379ce6d96b3be80b1a7c1e` |

The `protein-synthesis-netlify.zip` archive was rebuilt and checked against the app files. Chrome checks covered link targets, keyboard focus, a 320 to 1366 pixel viewport range, 200% text, extra letter spacing and high contrast. Human review of the science, speech, captions, screen reader behavior and physical mobile devices remains open.

## Previous releases

The following records describe earlier versions. Use the file sizes, checksums and navigation above for this release.

## Chapter 4 update · December 14, 2026

[Production](https://dr-garcia-protein-synthesis.netlify.app/) · [Verified deployment](https://6b202261b8a61fb296d6db6c--dr-garcia-protein-synthesis.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-protein-synthesis)

Share [Chapter 4 Metabolism](https://dr-garcia-chapter-4.netlify.app/) with students. The header now links to the chapter home and the other three lessons, including [DNA versus RNA](https://dr-garcia-dna-versus-rna.netlify.app/). The current lesson is marked. This release changes navigation only. The original animation and activities are unchanged.

The Desktop folder is `Protein Synthesis`. The refreshed local archive is `protein-synthesis-netlify.zip`. The Netlify CLI published the app directory directly. Future Git pushes alone do not update this site. In Chrome, all four outgoing links and the four incoming routes worked by keyboard. Checked layouts at 320, 390, 768 and 1366 CSS pixels with default settings and with 200% text, expanded spacing and high contrast. Physical-device and assistive-technology review remain open.

## Original production notes

[Production](https://dr-garcia-protein-synthesis.netlify.app/) · [Netlify deployment](https://6b1fe84bbf50d35c2320a39c--dr-garcia-protein-synthesis.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-protein-synthesis)

The project lives in the Protein Synthesis folder on the Desktop beside Metabolism and Fermentation. The production generator and the student app share this repository. The Netlify CLI published the app directory directly to the new site. Automatic deployment on Git push is not configured. The two earlier projects were left unchanged.

## Deliverables

- Local master in `Video/Protein Synthesis.mp4` with sidecar English captions and descriptive transcript. It contains 4,428 frames at 24 fps, 1920 × 1080 H.264, mono AAC, English selectable subtitles, eight lessons and credits. Duration is approximately 3 minutes 5 seconds. Preserve this 179,550,640-byte master separately.
- Browser video in `app/media/protein-synthesis.mp4` at 1280 × 720 with fast start, 44,953,722 bytes. The published app includes captions, stills, three scenario recordings, the transcript and all assets. Local upload archive `protein-synthesis-netlify.zip` contains the site and Netlify headers at the root.
- Git includes the browser copy, player, lesson activities, generator and notes. The master, ZIP, raw structures, model weights, cache and original course materials stay outside Git.

## Instructional choices and sources

The lesson uses the Chapter 4 outline §4.5, particularly the worksheet in part J. It interprets the supplied strand as template DNA running 3′ to 5′. The walkthrough displays fully complementary anticodons in the opposite direction to the mRNA. It omits untranslated regions and notes wobble pairing separately. The four-residue product illustrates reading order. A separate myoglobin model illustrates function in muscle.

The teaching sequence draws on Alberts et al., [From DNA to RNA](https://www.ncbi.nlm.nih.gov/books/NBK26887/) and [From RNA to Protein](https://www.ncbi.nlm.nih.gov/books/NBK26829/), the NCBI [standard genetic code](https://www.ncbi.nlm.nih.gov/Taxonomy/Utils/wprintgc.cgi) and [Serum Myoglobin](https://www.ncbi.nlm.nih.gov/books/NBK470441/).

The renderer adapts the earlier [Fermentation production code](https://github.com/victogarcia4/dr-garcia-fermentation/tree/5234f51ff9bd933f6ad052fca347319356ea5715/production) and shared [Cellular Respiration optics](https://github.com/victogarcia4/dr-garcia-cellular-respiration/blob/93278d261af8ba72997c9121c1444a0854845f5a/production/optics.py). The new scenes combine procedural geometry with simplified coordinate models from RCSB PDB [5FLM](https://www.rcsb.org/structure/5FLM), [4UG0](https://www.rcsb.org/structure/4UG0), [1EHZ](https://www.rcsb.org/structure/1EHZ) and [1MBN](https://www.rcsb.org/structure/1MBN). The yeast tRNA illustrates overall shape across different carriers. Oxygen motion is illustrative. Subunit separation, positions, timing, base markers and scale are schematic. The voice is synthetic US English Kokoro v1 af_heart at speed 1.02. The campus logo and portrait come from the supplied teaching assets.

## Preview and rebuild

Serve the static app with `python production/preview.py` at [localhost](http://127.0.0.1:4492/). Rebuilding on Windows uses Python 3.12, the packages in production/requirements.txt, Segoe UI fonts and OpenGL 3.3. Set KOKORO_DIR to the folder containing kokoro-v1.0.onnx and voices-v1.0.bin. The first render downloads the four structures. Back up any earlier exports before rebuilding.

~~~powershell
python -X utf8 production/voice.py
python -X utf8 production/movie.py
python -X utf8 production/movie.py render
python -X utf8 production/package.py
python -X utf8 production/archive.py
~~~

The second command generates previews. Recheck the cues, scene links, frame selections, both transcripts, and duration after script changes. Start with a fresh audio cache when changing voice settings.

## Verification

- Both videos decoded to the end with FFmpeg. Reviewed sample frames, sampled narration and checked that 48 ordered WebVTT cues match the script and fit the timeline.
- Chrome via Playwright passed local and live playback, rate changes, captions, eight chapter seeks, transcript navigation, still listening, all five codons, the Met–Asn–Val–Ser chain, eight structure selections, three scenario recordings, practice with feedback and reset, keyboard shortcut disabling, Alt+A, persistent settings, reset and reduced motion. Direct file playback and the 31-cue fallback passed.
- Document width checks passed at 320, 390, 768, 1024 and 1440 CSS pixels, including 200% text with expanded spacing and high contrast. The final local and live HTTP browser runs reported no page exceptions or HTTP errors.
- Verified the ZIP and all 23 live files byte for byte. A whole-file verification transfer ended early, so the MP4 was checked in 43 ranges. Netlify served HTTP 206 and text/vtt as expected.
- Faculty content review, full human narration and caption review, assistive technology, physical devices and other browsers remain open. WCAG 2.2 AA is a design target.

### SHA-256

~~~text
6392604D37CD9E957C28CFC8C131FBC20A629E076D4B3F7E4CBA3857F05C98F8  Video/Protein Synthesis.mp4
4DEF2A4BCFC0B256046320E2FD8F3AC2D6C358A9480FEF0209AB26462CF45A32  app/media/protein-synthesis.mp4
~~~
