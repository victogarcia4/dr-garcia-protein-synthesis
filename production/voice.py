"""Build the timed English master and study audio. KOKORO_DIR contains Kokoro v1 weights."""

from pathlib import Path
import os
import json
import numpy as np
import soundfile as sf
import subprocess
import imageio_ffmpeg
import hashlib
from kokoro_onnx import Kokoro

os.chdir(Path(__file__).resolve().parent)
Path("cache").mkdir(exist_ok=True)
model = Path(os.environ["KOKORO_DIR"])
k = Kokoro(str(model / "kokoro-v1.0.onnx"), str(model / "voices-v1.0.bin"))
voice = "af_heart"
assert voice in k.get_voices()
scenes = [
    (
        "Protein synthesis",
        "From gene to protein",
        [
            "How does a muscle cell make a protein that can hold oxygen?",
            "The instructions are stored in DNA, inside the nucleus.",
            "Follow the message from a gene to a ribosome, where the cell builds a chain of amino acids.",
        ],
    ),
    (
        "Transcription",
        "Nucleus",
        [
            "Look closely at the double helix. A short stretch of DNA opens.",
            "An enzyme called RNA polymerase uses one strand as a template.",
            "It links RNA nucleotides together, building a complementary strand in the five prime to three prime direction.",
            "In RNA, uracil takes the place of thymine. So the DNA template letters T, A, C give us A, U, G.",
        ],
    ),
    (
        "Preparing the message",
        "Nucleus to cytoplasm",
        [
            "The first RNA copy needs some editing.",
            "In a typical human cell, a cap protects one end, and a tail of adenines protects the other.",
            "During splicing, the cell removes segments called introns and joins the remaining exons.",
            "The mature messenger RNA passes through a nuclear pore. The DNA stays behind.",
        ],
    ),
    (
        "Finding the start",
        "Translation  •  initiation",
        [
            "In the cytoplasm, the small ribosomal subunit scans the message with an initiator transfer RNA.",
            "A group of three letters on the message is a codon.",
            "At the start codon, A, U, G, the initiator brings the first amino acid, methionine.",
            "The large subunit joins. The start position sets the reading frame for all the codons that follow.",
        ],
    ),
    (
        "Matching the codon",
        "Transfer RNA",
        [
            "Try a short example. After the start codon, the next three letters are A, A, C.",
            "A transfer RNA carries an amino acid at one end and has a three-base anticodon at the other.",
            "The anticodon pairs with the codon in the opposite direction. Here, U pairs with A, and G pairs with C.",
            "This transfer RNA delivers asparagine, the second amino acid in our example.",
        ],
    ),
    (
        "Growing the chain",
        "Translation  •  elongation",
        [
            "Inside the large subunit, ribosomal RNA helps form a peptide bond.",
            "The first amino acid joins the second. The growing chain is now attached to the second transfer RNA.",
            "The ribosome advances one codon along the message. The empty transfer RNA leaves.",
            "The next two codons add valine and then serine. Count the four amino acids in the chain.",
        ],
    ),
    (
        "Reading the stop signal",
        "Translation  •  termination",
        [
            "Now the ribosome reaches U, A, A. Does that mean a fifth amino acid?",
            "This is a stop codon. A release factor binds in place of a transfer RNA.",
            "The completed chain separates from the last transfer RNA.",
            "The ribosomal subunits come apart and can be used again.",
        ],
    ),
    (
        "From shape to function",
        "Muscle cell",
        [
            "Our four amino acids illustrate the code. Real proteins are usually much longer.",
            "Consider a different example, myoglobin, a protein found in muscle.",
            "Its amino acid sequence helps it fold into a shape with a pocket for a group called heme.",
            "Iron in the heme binds oxygen. That is how a sequence of DNA letters helps muscle store oxygen.",
        ],
    ),
]
experiments = [
    "If a message stays inside the nucleus, ribosomes in the cytoplasm cannot reach it. The cell can still transcribe the gene, but it cannot translate that trapped copy.",
    "The start codon sets the reading frame. If the ribosome skips that start, it may use a later start site or fail to make a chain. Starting later can leave out part of the protein.",
    "A stop signal in the third position would release the chain after just two amino acids. The remaining codons would not contribute to this chain. A shortened protein may lose its function.",
]


def speak(s):
    for a, b in [
        ("DNA", "D N A"),
        ("RNA", "R N A"),
        ("heme", "heem"),
        ("A, U, G", "ay, you, gee"),
        ("A, A, C", "ay, ay, see"),
        ("T, A, C", "tee, ay, see"),
        ("U, A, A", "you, ay, ay"),
        ("U pairs with A", "you pairs with ay"),
        ("G pairs with C", "gee pairs with see"),
    ]:
        s = s.replace(a, b)
    file = Path("cache/" + hashlib.sha256((voice + s).encode()).hexdigest()[:14] + ".wav")
    if not file.exists():
        x, sr = k.create(s, voice=voice, lang="en-us", speed=1.02)
        assert sr == 24000
        x = x / max(0.01, np.max(abs(x))) * 0.83
        sf.write(file, x, sr)
    return sf.read(file, dtype="float32")[0]


def stamp(t):
    ms = round(t * 1000)
    return f"00:{ms // 60000:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


parts = []
cues = []
chapters = []
n = 0


def add(x):
    global n
    parts.append(x)
    n += len(x)


def delay(t):
    add(np.zeros(int(24000 * t), np.float32))


for i, (title, loc, lines) in enumerate(scenes):
    chapter = dict(title=title, loc=loc, start=n / 24000, lines=[])
    delay(0.65 if i else 1)
    for s in lines:
        start = n / 24000
        x = speak(s)
        add(x)
        end = n / 24000
        print(round(start, 2), round(end - start, 1), s, flush=True)
        chapter["lines"].append([start, end, s])
        import textwrap

        chunks = textwrap.wrap(s, 39, break_long_words=False)
        if len(chunks) > 2:
            j = min(range(1, len(s)), key=lambda j: abs(j - len(s) / 2) if s[j] == " " else 999)
            chunks = [s[:j], s[j + 1 :]]
        else:
            chunks = [s]
        t = start
        for ix, a in enumerate(chunks):
            stop = end + 0.14 if ix == len(chunks) - 1 else start + (end - start) * len(a) / len(s)
            if len(a) > 41:
                mid = min([j for j, c in enumerate(a) if c == " "], key=lambda j: abs(j - len(a) / 2))
                a = a[:mid] + "\n" + a[mid + 1 :]
            cues.append(f"{stamp(t)} --> {stamp(stop)}\n" + a)
            t = stop
        delay(0.38)
    delay(0.52)
    chapter["end"] = n / 24000
    chapters.append(chapter)
delay(4)
sf.write("cache/voice.wav", np.concatenate(parts), 24000)
Path("cache/scenes.json").write_text(json.dumps(chapters, indent=2))
Path("../app/data.js").write_text(
    "const chapters=" + json.dumps(chapters) + ";\nconst cases=" + json.dumps(experiments) + ";\n"
)
Path("../app/media/English.vtt").write_text("WEBVTT\n\n" + "\n\n".join(cues) + "\n", encoding="utf8")
for i, s in enumerate(experiments):
    x = np.concatenate([np.r_[speak(a + "."), np.zeros(9000)] for a in s[:-1].split(". ")])
    sf.write(f"cache/case{i}.wav", x, 24000)
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-y",
            "-i",
            f"cache/case{i}.wav",
            f"../app/media/case{i}.mp3",
        ],
        check=True,
    )
