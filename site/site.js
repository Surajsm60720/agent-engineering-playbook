const $ = (selector) => document.querySelector(selector);
const skills = Object.entries(catalog.packs).flatMap(([pack, entries]) =>
  entries.map(([name, description, guide]) => [name, description, pack, guide]),
);
const library = {
  Skills: skills,
  Agents: catalog.roles,
  Instructions: [
    [
      "Engineering defaults",
      "AGENTS.md sets the scope, code conventions and verification expectations.",
      "Start with the smallest complete change and test through the real entry point.",
    ],
    [
      "Project guide",
      "ENGINEERING.md connects project constraints to the build and test workflow.",
      "Record the commands, interfaces and deployment details specific to your project.",
    ],
    [
      "Claude instructions",
      "CLAUDE.md imports the shared project defaults.",
      "Keep common project instructions in AGENTS.md so both files stay aligned.",
    ],
    [
      "Context management",
      "A local checkpoint carries decisions, tests and next steps into a new session.",
      "Use context-audit to distinguish cache misses from time spent waiting for tools.",
    ],
    [
      "Project wiki",
      "An index links topics to source files, decisions and verification commands.",
      "Follow the index to the relevant module and verify important claims in source.",
    ],
  ],
  Plugin: [
    [
      "personal-engineering",
      "One bundle of skills and agent roles with manifests for Codex, Claude Code and Cursor.",
      "The portable manifest describes the bundle. Native manifests connect it to each client. The project installer always includes the core pack and lets you add selected packs. Choose one loading route per project to avoid duplicate entries.",
    ],
  ],
};
const adapters = [
  [
    "Codex",
    "The plugin exposes skills from the skills directory. The personal launcher also links the reviewer definitions into the isolated Codex profile. In the CLI, type $ to choose a skill.",
  ],
  [
    "Claude Code",
    "Load the plugin folder with --plugin-dir. Claude discovers the skills and agents in the bundle and groups commands under /personal-engineering:.",
  ],
  [
    "Cursor",
    "The manifest points to both skills and agents. The personal editor profile links them into the user catalog. Select a skill in the slash menu or reference its SKILL.md directly.",
  ],
  [
    "Generic LLM",
    "Supply the project instructions, the relevant skill and any reviewer brief. Use a fresh conversation for a second pass if the client lacks delegation.",
  ],
];
const client = $("#client");
const host = $("#prompt-host");
for (const option of client.options) host.add(option.cloneNode(true));
const filter = $(".filters select");
filter.add(new Option("All packs", ""));
for (const pack in catalog.packs)
  filter.add(new Option(pack.toUpperCase(), pack));
let category = "Skills";
const search = $("input");
const command = (name, index) =>
  ["$", "/personal-engineering:", "/", "Use the skill "][index] + name;

let expanded = false;
const more = $("#more");
more.onclick = () => {
  expanded = !expanded;
  render();
  if (expanded) document.querySelectorAll("summary")[6].focus();
  else $(".tabs button").focus();
};
function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

function updatePrompt(block) {
  block.querySelector("code").textContent =
    command(block.dataset.skill, host.selectedIndex) +
    " " +
    block.dataset.example;
  block.querySelector("button").textContent = "Copy prompt";
}

function skillPanel(panel, name, pack, [workflow, example]) {
  panel.append(
    element("h3", pack.toUpperCase() + " pack"),
    element("p", workflow),
  );
  const block = document.createElement("div");
  block.className = "prompt";
  block.dataset.skill = name;
  block.dataset.example = example;
  const copy = element("button", "Copy prompt");
  const code = document.createElement("code");
  copy.onclick = async () => {
    try {
      await navigator.clipboard.writeText(code.textContent);
      copy.textContent = "Copied";
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(code);
      copy.textContent = "Select and copy";
    }
  };
  copy.setAttribute("aria-live", "polite");
  block.append(code, copy);
  updatePrompt(block);
  panel.append(block);
}

function render() {
  const isSkill = category === "Skills";
  filter.hidden = !isSkill;
  $(".host").hidden = !isSkill;
  const query = search.value.trim().toLowerCase();
  const entries = library[category].filter(
    (row) =>
      (!isSkill || !filter.value || filter.value === row[2]) &&
      row
        .join(" ")
        .replaceAll("-", " ")
        .toLowerCase()
        .includes(query.replaceAll("-", " ")),
  );
  $("output").textContent =
    entries.length + (entries.length === 1 ? " result" : " results");
  const results = $("#results");
  results.replaceChildren();
  if (!entries.length) {
    const clear = document.createElement("button");
    clear.textContent = "Clear search and filters";
    clear.onclick = () => {
      search.value = filter.value = "";
      render();
      search.focus();
    };
    results.append(clear);
  }
  const preview = isSkill && !query && !filter.value && entries.length > 6;
  more.hidden = !preview;
  more.textContent = expanded
    ? "Show fewer skills"
    : "Show all " + entries.length + " skills";
  more.setAttribute("aria-expanded", expanded);
  for (const [name, description, extra, guide] of preview && !expanded
    ? entries.slice(0, 6)
    : entries) {
    const item = document.createElement("details");
    const summary = document.createElement("summary");
    const title = document.createElement("strong");
    title.textContent = name;
    const copy = document.createElement("small");
    copy.textContent = description;
    summary.append(title, copy);
    const body = document.createElement("div");
    body.className = "panel";
    if (isSkill) skillPanel(body, name, extra, guide);
    else {
      body.append(element("p", extra));
      if (category === "Plugin") {
        for (const [label, explanation] of adapters)
          body.append(element("h3", label), element("p", explanation));
        const link = element("a", "Try a handoff ↓");
        link.href = "#setup";
        body.append(link);
      }
    }
    item.append(summary, body);
    results.append(item);
  }
}
for (const key in library) {
  const button = document.createElement("button");
  button.textContent = key;
  button.setAttribute("aria-pressed", key === category);
  button.onclick = () => {
    category = key;
    search.placeholder = "Search " + key.toLowerCase();
    for (const tab of $(".tabs").children)
      tab.setAttribute("aria-pressed", tab === button);
    filter.value = search.value = "";
    render();
  };
  $(".tabs").append(button);
}
filter.onchange = search.oninput = render;
render();

client.onchange = host.onchange = (event) => {
  const index = event?.target.selectedIndex ?? 0;
  client.selectedIndex = host.selectedIndex = index;
  document.querySelectorAll(".prompt").forEach(updatePrompt);
  $("#route").textContent = adapters[index][1];
  $("#example").textContent =
    command("checkpoint", index) + "\n" + command("resume-work", index);
};
client.onchange();

// Draw the exploded stack in an isometric coordinate system.
const stack = $(".stack");
let ctx = $("canvas").getContext("2d");
ctx.scale(2, 2);
const ink = "#202321";
function line(points, fill, stroke = ink, width = 1) {
  ctx.beginPath();
  for (const point of points) ctx.lineTo(...point);
  if (fill) {
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
  }
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = width;
    ctx.stroke();
  }
}
function dot(x, y, r, color) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, 2 * Math.PI);
  ctx.fillStyle = color;
  ctx.fill();
}
for (let x = 15; x < 646; x += 16)
  for (let y = 14; y < 595; y += 16) {
    const opacity =
      0.38 * Math.max(0, 1 - Math.pow(Math.hypot(x - 325, y - 300) / 326, 4));
    dot(x, y, 0.95, "rgba(47,55,48," + opacity + ")");
  }
for (const x of [58, 592])
  for (const y of [92, 508]) {
    line(
      [
        [x - 6, y],
        [x + 6, y],
      ],
      null,
    );
    line(
      [
        [x, y - 6],
        [x, y + 6],
      ],
      null,
    );
  }
const point = (x, y, z) => [325 + (x - y) * 1.18, z + (x + y - 200) * 0.6];
for (let i = 0; i < 200; i += 2) {
  line([point(i, 200, 462), point(200, i, 462)], null, "#abaea5", 0.8);
}
for (const [x, y] of [
  [0, 0],
  [200, 0],
  [0, 200],
  [200, 200],
]) {
  ctx.setLineDash([4, 5]);
  line([point(x, y, 132), point(x, y, 450)], null, "#74766e");
  ctx.setLineDash([]);
}
function sheet(z, face, side, thickness) {
  // Each plate is painted once. Only the composited layers move.
  const layer = $("canvas").cloneNode();
  stack.append(layer);
  layer.style.setProperty("--offset", ((428 - z) / 90) * 12 + "%");
  ctx = layer.getContext("2d");
  ctx.scale(2, 2);
  const p = (x, y, h = 0) => point(x, y, z + h);
  line(
    [p(0, 200), p(200, 200), p(200, 200, thickness), p(0, 200, thickness)],
    side,
  );
  line(
    [p(200, 0), p(200, 200), p(200, 200, thickness), p(200, 0, thickness)],
    ink,
  );
  for (let x = 1; x < 200; x += 2)
    line([p(x, 200), p(x, 200, thickness)], null, ink, 0.65);
  line([p(0, 0), p(200, 0), p(200, 200), p(0, 200)], face);
  ctx.save();
  ctx.transform(1.18, 0.6, -1.18, 0.6, 325, z - 120);
  if (z === 158) {
    for (let i = 5; i < 200; i += 5)
      for (let j = 5; j < 200; j += 5) dot(i, j, 0.6, "#cc4318");
    line(
      [
        [56, 72],
        [70, 72],
        [100, 102],
        [70, 132],
        [50, 132],
        [80, 102],
        [50, 72],
      ],
      ink,
      null,
    );
    line(
      [
        [99, 119],
        [150, 119],
        [150, 132],
        [99, 132],
      ],
      ink,
      null,
    );
  } else {
    for (let i = 10; i < 200; i += 10) {
      line(
        [
          [0, i],
          [200, i],
        ],
        null,
        "#74766e",
        0.55,
      );
      line(
        [
          [i, 0],
          [i, 200],
        ],
        null,
        "#74766e",
        0.55,
      );
    }
    for (let i = 20; i < 190; i += 40)
      for (let j = 20; j < 190; j += 40) dot(i, j, 2.6, ink);
  }
  for (const x of [10, 190])
    for (const y of [10, 190]) {
      dot(x, y, 4, ink);
      dot(x, y, 2, face);
    }
  ctx.restore();
}
sheet(428, "#e8e9e1", "#f6f6ee", 15);
sheet(338, "#faf9f5", "#faf9f5", 9);
sheet(248, "#faf9f5", "#faf9f5", 9);
sheet(158, "#ff602b", "#ff602b", 15);

stack.onclick = () => {
  const closed = stack.classList.toggle("closed");
  stack.setAttribute(
    "aria-label",
    (closed ? "Expand" : "Collapse") + " the illustrated stack",
  );
};

for (const answer of document.querySelectorAll(".quiz button")) {
  answer.onclick = () => {
    for (const option of document.querySelectorAll(".quiz button"))
      option.setAttribute("aria-pressed", option === answer);
    const correct = answer === $(".quiz button");
    $(".quiz [role=status]").textContent =
      (correct ? "Correct. " : "The answer is zero. ") +
      "The build takes 12 seconds either way. The search finishes while the build is still running.";
  };
}
