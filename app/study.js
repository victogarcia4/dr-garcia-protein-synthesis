"use strict";
const $ = (id) => document.getElementById(id);
const video = $("film"),
  sound = $("listen"),
  experiment = $("explain");
let player = video,
  current = -1,
  shortcuts = true;
try {
  shortcuts = localStorage.getItem("protein-synthesis-keys") !== "off";
} catch {}
// Browsers commonly block external caption requests under file://.
if (location.protocol === "file:" && typeof VTTCue === "function") {
  const track = video.querySelector("track");
  track.remove();
  const local = video.addTextTrack("captions", "English", "en");
  local.mode = "hidden";
  for (const ch of chapters)
    for (const [start, end, text] of ch.lines)
      local.addCue(new VTTCue(start, end + 0.14, text));
}
const slides = [
  "cover",
  "transcribe",
  "splice",
  "start",
  "match",
  "chain",
  "stop",
  "fold",
];
const descriptions = [
  "Two twisting DNA strands frame the title. The lesson follows information from DNA to RNA to a chain of amino acids.",
  "The helix opens around a violet polymerase. A gold RNA strand grows from it. Template DNA 3′–TAC–5′ corresponds to RNA 5′–AUG–3′.",
  "A cap and tail appear. A violet intron moves away and the two gold exons join. The message passes through a pore from nucleus to cytoplasm.",
  "The small subunit and initiator tRNA reach AUG. The large subunit joins. From 5′ to 3′, the message reads AUG, AAC, GUU, AGC, UAA.",
  "An asparagine-bearing tRNA docks above the second codon. Its anticodon 3′–UUG–5′ pairs with 5′–AAC–3′.",
  "Successive tRNAs bring amino acids as the ribosome advances. The chain grows in order from methionine to asparagine, valine and serine.",
  "A release factor occupies the site over UAA. The four beads move away together and the ribosomal subunits separate.",
  "The short example leaves the screen. A separate, folded myoglobin model rotates. Two white spheres represent one oxygen molecule binding to iron in the heme pocket.",
];
const stamp = (t) =>
  String(Math.floor(t / 60)).padStart(2, "0") +
  ":" +
  String(Math.floor(t % 60)).padStart(2, "0");
const press = (el, b) => el.setAttribute("aria-pressed", String(b));
$("chapters").innerHTML = chapters
  .map(
    (ch, i) =>
      "<button><b>0" +
      (i + 1) +
      "</b><span>" +
      ch.title +
      "</span><time>" +
      stamp(ch.start) +
      "</time></button>",
  )
  .join("");
const buttons = [...$("chapters").children];
buttons.forEach(
  (b, i) => (b.onclick = () => jump(chapters[i].start + 0.46, !player.paused)),
);
function update() {
  const t = player.currentTime;
  const n = Math.max(
    0,
    chapters.findLastIndex((ch) => ch.start <= t),
  );
  const ch = chapters[n];
  if (n !== current) {
    buttons.forEach((b, i) => b.setAttribute("aria-current", String(i === n)));
    $("where").textContent = "0" + (n + 1) + "  /  " + ch.loc;
    const still = $("still").querySelector("img");
    still.src = "media/" + slides[n] + ".jpg";
    still.alt = descriptions[n];
    current = n;
  }
  const phrase = ch.lines.findLast((l) => l[0] <= t);
  $("words").textContent =
    t >= ch.end
      ? "Created by Dr. Victor Garcia Martinez, MSN-FNP, RN · Lone Star College-North Harris"
      : phrase?.[2] || descriptions[n];
  $("watch").textContent = player.ended
    ? "Replay journey"
    : player.paused
      ? "Play journey"
      : "Pause journey";
}
function toggle() {
  if (player.paused)
    player.play().catch(() => {
      $("words").textContent = "Use the media controls to start playback.";
    });
  else player.pause();
}
function jump(t, resume = false, focus = false) {
  experiment.pause();
  player.pause();
  player.currentTime = t;
  update();
  if (resume) toggle();
  if (focus) {
    $("journey").focus();
    $("journey").scrollIntoView({ block: "start" });
  }
}
function mode(reduce) {
  const next = reduce ? sound : video;
  if (next === player) return;
  player.pause();
  const t = player.currentTime;
  next.preload = "metadata";
  next.volume = player.volume;
  next.muted = player.muted;
  next.playbackRate = player.playbackRate;
  next.currentTime = t;
  player = next;
  video.hidden = reduce;
  $("still").hidden = !reduce;
  press($("motion"), reduce);
  $("cc").hidden = reduce;
  update();
}
$("watch").onclick = toggle;
$("motion").onclick = () => mode(player === video);
document.addEventListener("lsc-accessibility-change", (e) =>
  mode(e.detail.reduceMotion),
);
mode(window.LSCAccessibility?.prefersReducedMotion() || false);
for (const el of [sound, video]) {
  for (const ev of ["play", "timeupdate", "pause", "ended", "seeked"])
    el.addEventListener(ev, () => {
      if (el === player) update();
    });
  el.onplay = () => experiment.pause();
  el.onratechange = () => {
    if (el === player) {
      $("rate").value = el.playbackRate + "×";
      experiment.playbackRate = el.playbackRate;
    }
  };
  el.onvolumechange = () => {
    experiment.volume = el.volume;
    experiment.muted = el.muted;
  };
}
experiment.onplay = () => player.pause();
$("rate").onchange = () =>
  (player.defaultPlaybackRate = player.playbackRate =
    parseFloat($("rate").value));
function captions() {
  const track = video.textTracks[0];
  track.mode = track.mode === "showing" ? "disabled" : "showing";
  press($("cc"), track.mode === "showing");
}
$("cc").onclick = captions;
video.textTracks.onchange = () =>
  press($("cc"), video.textTracks[0].mode === "showing");
update();
function showDialog(script) {
  player.pause();
  experiment.pause();
  $("dialogtitle").textContent = script ? "Transcript" : "Keyboard shortcuts";
  $("inside").innerHTML = script
    ? '<a href="transcript.txt">Descriptive transcript</a>' +
      chapters
        .map(
          (ch, i) =>
            "<h3>" +
            ch.title +
            '</h3><p class="muted">' +
            descriptions[i] +
            "</p>" +
            ch.lines
              .map(
                ([t, end, s]) =>
                  '<button data-sec="' +
                  t +
                  '"><time>' +
                  stamp(t) +
                  "</time>" +
                  s +
                  "</button>",
              )
              .join(""),
        )
        .join("")
    : "<p><b>K</b> plays or pauses the journey.</p><p><b>J</b> goes back 10 seconds. <b>L</b> skips ahead 10 seconds.</p><p><b>C</b> toggles video captions.</p><p><b>T</b> opens the transcript. Select a line to hear it.</p><p><b>Alt + A</b> opens accessibility preferences.</p><p><b>Escape</b> closes a dialog.</p><p>These shortcuts are active outside media controls, form fields and dialogs.</p>";
  if (!script) {
    const label = document.createElement("label"),
      checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = shortcuts;
    checkbox.onchange = () => {
      shortcuts = checkbox.checked;
      try {
        localStorage.setItem(
          "protein-synthesis-keys",
          shortcuts ? "on" : "off",
        );
      } catch {}
    };
    label.append(checkbox, "Enable single-letter shortcuts");
    $("inside").prepend(label);
  }
  $("modal").showModal();
  $("modal").scrollTop = 0;
}
$("inside").onclick = (e) => {
  const b = e.target.closest("[data-sec]");
  if (b) {
    $("modal").close();
    jump(+b.dataset.sec, true, true);
  }
};
$("script").onclick = () => showDialog(true);
$("keys").onclick = () => showDialog(false);
$("close").onclick = () => $("modal").close();
document.addEventListener("keydown", (e) => {
  if (
    !shortcuts ||
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    document.querySelector("dialog[open]") ||
    e.target.closest("input,select,audio,video,textarea")
  )
    return;
  const key = e.key.toLowerCase();
  if (key === "k") toggle();
  if (key === "j" || key === "l")
    jump(
      Math.max(
        0,
        Math.min(
          player.duration || 184.5,
          player.currentTime + (key === "j" ? -10 : 10),
        ),
      ),
      !player.paused,
    );
  if (key === "c" && player === video) captions();
  if (key === "t") showDialog(true);
});
const features = [
  [
    "DNA",
    "cover",
    69,
    46,
    "The double helix holds genetic information. The cell reads one strand of a gene to make a complementary RNA copy.",
    15.6,
  ],
  [
    "RNA polymerase II",
    "transcribe",
    62,
    44,
    "This enzyme travels along the DNA template and links RNA nucleotides. The new RNA grows at its 3′ end.",
    20.01,
  ],
  [
    "mRNA",
    "transcribe",
    40,
    67,
    "The gold strand is the newly made RNA. After processing, messenger RNA carries the information to a ribosome.",
    24.83,
  ],
  [
    "Ribosome",
    "start",
    21,
    28,
    "The large subunit is above the message. The small subunit below helps read it. Both contain rRNA and proteins.",
    79.21,
  ],
  [
    "tRNA",
    "match",
    49,
    43,
    "Transfer RNA connects two kinds of information. It carries an amino acid at one end and recognizes an mRNA codon with its anticodon at the other.",
    92.1,
  ],
  [
    "Peptide",
    "chain",
    61,
    34,
    "The four linked beads represent methionine, asparagine, valine and serine in that order. Peptide bonds hold them together.",
    117.81,
  ],
  [
    "Release factor",
    "stop",
    79,
    39,
    "This factor recognizes a stop codon and promotes release of the chain from its final tRNA.",
    143.09,
  ],
  [
    "Myoglobin",
    "fold",
    64,
    48,
    "This muscle protein folds around heme. Iron in the heme can bind oxygen reversibly.",
    162.78,
  ],
];
function selectFeature(i) {
  const [name, n, x, y, body] = features[i];
  $("anatomy").src = "media/" + n + ".jpg";
  $("anatomy").alt = "The ring marks " + name + ". " + body;
  $("pin").style.left = x + "%";
  $("pin").style.top = y + "%";
  $("structureText").innerHTML =
    "<h3>" + name + "</h3><p>" + body + "</p><button>Review the scene</button>";
  $("structureText").querySelector("button").onclick = () =>
    jump(features[i][5], true, true);
  [...$("structures").children].forEach((b, j) => press(b, i === j));
}
features.forEach(([name], i) => {
  const b = document.createElement("button");
  b.textContent = name;
  b.onclick = () => {
    player.pause();
    selectFeature(i);
  };
  $("structures").append(b);
});
selectFeature(0);
document.querySelectorAll("[data-view]").forEach(
  (b) =>
    (b.onclick = () => {
      player.pause();
      experiment.pause();
      document.querySelectorAll("[data-view]").forEach((a) => {
        press(a, a === b);
        $(a.dataset.view).hidden = a !== b;
      });
    }),
);
function condition() {
  player.pause();
  experiment.pause();
  const i = $("condition").selectedIndex;
  $("changed").textContent = $("condition").options[i].text;
  $("normal").textContent = [
    "After processing, a mature message usually travels through a nuclear pore into the cytoplasm.",
    "The initiator tRNA normally pairs with AUG to establish the reading frame.",
    "The example normally ends at its fifth codon, after four amino acids have joined the chain.",
  ][i];
  $("result").textContent = cases[i];
  experiment.defaultPlaybackRate = player.playbackRate;
  experiment.src = "media/case" + i + ".mp3";
  experiment.playbackRate = player.playbackRate;
  document.querySelector(".review").onclick = () =>
    jump([55.95, 73.09, 138.06][i], true, true);
}
$("condition").onchange = condition;
condition();
const quiz = [
  [
    "Which molecule does RNA polymerase make from a DNA template?",
    ["A folded protein", "An RNA transcript", "A chain of amino acids"],
    1,
    "RNA polymerase links complementary RNA nucleotides during transcription.",
    20.01,
  ],
  [
    "Which event joins exons in a typical human pre-mRNA?",
    ["Translation", "Peptide bond formation", "Splicing"],
    2,
    "Splicing removes introns and connects exons. The mature message can then leave the nucleus.",
    50,
  ],
  [
    "Which anticodon pairs directly with the codon 5′–AAC–3′?",
    ["3′–UUG–5′", "3′–AAC–5′", "3′–TTG–5′"],
    0,
    "The strands run in opposite directions. Each A pairs with U and the C pairs with G.",
    98.71,
  ],
  [
    "What happens when the ribosome reaches UAA in this example?",
    [
      "Another methionine is added.",
      "A release factor helps free the chain.",
      "The DNA leaves the nucleus.",
    ],
    1,
    "UAA is a stop signal. The chain has four amino acids even though the example has five codons.",
    143.09,
  ],
  [
    "How does the fold of myoglobin help muscle store oxygen?",
    [
      "The fold makes an mRNA copy.",
      "The fold creates a start codon.",
      "It creates a pocket for heme, whose iron binds oxygen.",
    ],
    2,
    "The amino acid sequence supports a three-dimensional shape that holds heme in place.",
    167.26,
  ],
];
let index = 0,
  score = 0,
  marked = false;
function ask(focus) {
  marked = false;
  $("feedback").textContent = "";
  $("revisit").hidden = true;
  $("submit").hidden = false;
  $("submit").textContent = "Check answer";
  const [q, options] = quiz[index];
  $("practice").innerHTML =
    "<fieldset><legend>" +
    (index + 1) +
    " of 5 · " +
    q +
    "</legend>" +
    options
      .map(
        (s, i) =>
          '<label><input type="radio" name="option" value="' +
          i +
          '">' +
          s +
          "</label>",
      )
      .join("") +
    "</fieldset>";
  if (focus) $("practice").querySelector("input").focus();
}
$("reset").onclick = () => {
  index = score = 0;
  ask(true);
};
$("submit").onclick = () => {
  if (marked) {
    if (++index < quiz.length) return ask(true);
    $("submit").hidden = $("revisit").hidden = true;
    $("practice").textContent = "";
    $("feedback").textContent = "You answered " + score + " of 5 correctly.";
    $("reset").focus();
    return;
  }
  const answer = $("practice").querySelector("input:checked");
  if (!answer) {
    $("feedback").textContent = "Choose one answer first.";
    return;
  }
  const correct = +answer.value === quiz[index][2];
  if (correct) score++;
  $("feedback").textContent =
    (correct ? "Correct. " : "Review this idea. ") + quiz[index][3];
  $("practice").querySelector("fieldset").disabled = true;
  marked = true;
  $("revisit").hidden = false;
  $("revisit").onclick = () => jump(quiz[index][4], true, true);
  $("submit").textContent = index === 4 ? "See score" : "Next question";
};
ask(false);

const units = [
  [
    "TAC",
    "AUG",
    "UAC",
    "Methionine",
    "The initiator tRNA recognizes AUG and positions the first amino acid. The ribosome reads the rest of the message in groups of three.",
    73.09,
  ],
  [
    "TTG",
    "AAC",
    "UUG",
    "Asparagine",
    "The next tRNA brings asparagine. The ribosome links methionine to asparagine with a peptide bond.",
    98.71,
  ],
  [
    "CAA",
    "GUU",
    "CAA",
    "Valine",
    "The ribosome moves along the message. The next tRNA delivers valine, the third amino acid.",
    130.88,
  ],
  [
    "TCG",
    "AGC",
    "UCG",
    "Serine",
    "Serine joins valine. Four amino acids are now linked, and one codon remains.",
    133.15,
  ],
  [
    "ATT",
    "UAA",
    null,
    "Stop and release",
    "A release factor recognizes UAA. No fifth amino acid is added. The four-amino-acid chain is released.",
    143.09,
  ],
];
let cursor = 0;
function decode(i) {
  cursor = i;
  const [dna, rna, anti, aa, why, t] = units[i];
  [...$("codons").children].forEach((b, j) => press(b, i === j));
  $("position").textContent = "Codon " + (i + 1) + " of 5";
  $("triplets").innerHTML = [
    ["DNA template", "3′ " + dna + " 5′"],
    ["mRNA codon", "5′ " + rna + " 3′"],
    ["tRNA anticodon", anti ? "3′ " + anti + " 5′" : "None"],
  ]
    .map(([label, code]) => "<div>" + label + "<b>" + code + "</b></div>")
    .join("");
  $("product").textContent = aa;
  $("reason").textContent = why;
  $("peptide").innerHTML = units
    .slice(0, Math.min(i + 1, 4))
    .map(
      (row, j) =>
        '<span role="listitem" aria-label="' +
        row[3] +
        '">' +
        ["Met", "Asn", "Val", "Ser"][j] +
        "</span>",
    )
    .join("");
  $("prev").disabled = i === 0;
  $("next").textContent = i === 4 ? "Restart" : "Next codon";
  $("replay").onclick = () => jump(t, true, true);
}
units.forEach((row, i) => {
  const b = document.createElement("button");
  b.textContent = row[1];
  b.setAttribute(
    "aria-label",
    row[1] + ", codon " + (i + 1),
  );
  b.onclick = () => decode(i);
  $("codons").append(b);
});
$("prev").onclick = () => {
  decode(cursor - 1);
  if (!cursor) $("codons").firstChild.focus();
};
$("next").onclick = () => decode((cursor + 1) % units.length);
decode(0);
