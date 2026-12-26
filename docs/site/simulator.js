// The simulator of the reach of a failure and of the order of repair.
// What it does: repeats the rules of src/archlab/topology.py in the browser and draws them.
// Who calls it: the page loads it once; tests/test_simulator.py runs the rules in Node and compares them with Python.
// What it returns: nothing in the page; the three rules as a module in Node.
//
//   click or switch -> reach() -> states -> draw()
//   Repair -> click -> needs running? -> yes: started / no: one wasted start

// A function around everything, so that no name leaks into the page.
(() => {
  // Strict mode turns silent mistakes into errors.
  "use strict";

  // The same rules as reach() in Python: one pass, because parts come after their needs.
  function reach(map, off, zone, wrong) {
    // Filled from the roots to the readers.
    const state = {};
    // The order of the file is the order of the needs.
    for (const part of map.parts) {
      // The states that arrive from below.
      const needed = part.needs.map((name) => state[name]);
      // Helpers can only make a part worse, never stop it.
      const used = part.uses.map((name) => state[name]);
      // Off by hand, or standing in the lost zone.
      const lost = off.has(part.name) || (zone && part.pinned);
      // The strongest state wins.
      if (lost || needed.includes("down")) state[part.name] = "down";
      // Healthy and wrong is worse than old.
      else if ((wrong && part.name === map.publisher) || [...needed, ...used].includes("wrong")) state[part.name] = "wrong";
      // Something below is old, or a helper is missing.
      else if (needed.includes("degraded") || used.some((one) => one !== "ok")) state[part.name] = "degraded";
      // Nothing arrived here.
      else state[part.name] = "ok";
    }
    // One word per part.
    return state;
  }

  // Needs first, as the file is written.
  const recoveryOrder = (map, state) => map.parts.map((part) => part.name).filter((name) => state[name] !== "ok");

  // The same count as replay() in Python.
  function replay(map, state, order) {
    // Parts that run already can carry others.
    const running = new Set(map.parts.map((part) => part.name).filter((name) => state[name] !== "down"));
    // Quick access to the needs.
    const needs = Object.fromEntries(map.parts.map((part) => [part.name, part.needs]));
    // Only parts that are down have to start.
    let waiting = order.filter((name) => !running.has(name));
    // Starts that failed.
    let wasted = 0;
    // Each round starts at least one part.
    while (waiting.length) {
      // The failed ones stay for the next round.
      waiting = waiting.filter((name) => {
        // Something below is still missing.
        const failed = !needs[name].every((need) => running.has(need));
        // Count the failure, or let the part carry others.
        if (failed) wasted += 1; else running.add(name);
        // True keeps the part on the list.
        return failed;
      });
    }
    // Zero for the right order.
    return wasted;
  }

  // Node has no page: hand out the rules and stop.
  if (typeof document === "undefined") {
    // The test reads them from here.
    module.exports = { reach, recoveryOrder, replay };
    // Nothing to draw.
    return;
  }

  // Short name, because the simulator has many small parts.
  const $ = (id) => document.getElementById(`sim-${id}`);
  // The same file that Python reads.
  const maps = JSON.parse($("data").textContent);
  // Words for people instead of words for the code.
  const WORDS = { ok: "works", degraded: "old or limited", wrong: "healthy but wrong", down: "stopped" };
  // The architecture on the screen.
  let name = Object.keys(maps)[0];
  // The parts that the reader switched off.
  let off = new Set();
  // The parts that run during a repair; null while the reader still breaks things.
  let running = null;
  // Starts that failed in this repair.
  let wasted = 0;

  // The depth of a part is one more than the deepest part below it.
  function depths(map) {
    // Filled in the order of the file.
    const depth = {};
    // Soft needs count too, so that every line goes down.
    for (const part of map.parts) depth[part.name] = Math.max(-1, ...[...part.needs, ...part.uses].map((one) => depth[one])) + 1;
    // One number per part.
    return depth;
  }

  // The switches and the clicks together give one picture.
  function current() {
    // Spreading every part is the answer to a lost zone, and to nothing else.
    const state = reach(maps[name], off, $("zone").checked && !$("spread").checked, $("wrong").checked);
    // During a repair the picture follows the parts that were started.
    if (running) for (const part of maps[name].parts) if (state[part.name] === "down" && running.has(part.name)) state[part.name] = "ok";
    // One word per part.
    return state;
  }

  // Builds the cards for one architecture; called only when it changes.
  function build() {
    // The chosen map.
    const map = maps[name];
    // Row number of each part.
    const depth = depths(map);
    // The old cards leave.
    $("rows").replaceChildren();
    // One row per depth.
    for (let level = 0; level <= Math.max(...Object.values(depth)); level += 1) {
      // The row centres its cards.
      const row = document.createElement("div");
      // The look comes from simulator.html.
      row.className = "depth";
      // The parts of this depth, in the order of the file.
      for (const part of map.parts.filter((one) => depth[one.name] === level)) {
        // A real button works with the keyboard without extra code.
        const card = document.createElement("button");
        // Not a button that sends a form.
        card.type = "button";
        // Found again by draw().
        card.dataset.part = part.name;
        // Name, service and state, each in its own line.
        card.append(...["b", "small", "em"].map((tag) => document.createElement(tag)));
        // The name never changes.
        card.children[0].textContent = part.name;
        // Break or repair, depending on the mode.
        card.addEventListener("click", () => press(part));
        // Next to its neighbours.
        row.append(card);
      }
      // Under the row before.
      $("rows").append(row);
    }
    // The name of the publisher differs in each architecture.
    $("publisher").textContent = `Release a mistake through the ${map.publisher}`;
    // The states and the lines.
    draw();
  }

  // Draws lines between the middle of two cards, wherever the browser placed them.
  function lines(state) {
    // The card of a part.
    const card = (one) => $("rows").querySelector(`[data-part="${one}"]`).getBoundingClientRect();
    // Positions are measured from the corner of the board.
    const base = $("board").getBoundingClientRect();
    // The old lines leave.
    $("lines").replaceChildren();
    // Both kinds of needs have lines.
    for (const part of maps[name].parts) for (const kind of ["needs", "uses"]) for (const need of part[kind]) {
      // SVG elements need their own namespace.
      const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
      // From the needed part to the part that needs it.
      const [from, to] = [card(need), card(part.name)];
      // From the lower edge to the upper edge.
      const place = { x1: from.left + from.width / 2 - base.left, y1: from.bottom - base.top, x2: to.left + to.width / 2 - base.left, y2: to.top - base.top };
      // Attributes are set one by one.
      for (const [key, value] of Object.entries(place)) line.setAttribute(key, value);
      // The failure travels where both ends are not well.
      line.setAttribute("class", `${kind}${state[need] !== "ok" && state[part.name] !== "ok" ? " hit" : ""}`);
      // Behind the cards.
      $("lines").append(line);
    }
  }

  // Colours, words and lines for the present state.
  function draw(message) {
    // One word per part.
    const state = current();
    // The chosen cloud decides the names of the services.
    const cloud = document.querySelector("[name=sim-cloud]:checked").value;
    // Every card of this architecture.
    for (const part of maps[name].parts) {
      // Built by build().
      const card = $("rows").querySelector(`[data-part="${part.name}"]`);
      // The class carries the colour.
      card.className = `part ${state[part.name]}`;
      // The service of the chosen cloud.
      card.children[1].textContent = part[cloud];
      // The state in words.
      card.children[2].textContent = WORDS[state[part.name]];
      // The tooltip explains what the part is for.
      card.title = `${part.name}: ${part.role}`;
    }
    // After the words, because they can change the height of a card.
    lines(state);
    // A click may bring its own message.
    $("answer").textContent = message ?? summary(state);
  }

  // The finding in words, with the numbers first.
  function summary(state) {
    // How many parts are in each state.
    const count = (word) => Object.values(state).filter((one) => one === word).length;
    // The three kinds of damage.
    const [down, wrong, old] = [count("down"), count("wrong"), count("degraded")];
    // The size of the architecture.
    const all = maps[name].parts.length;
    // Nothing is broken.
    if (!down && !wrong && !old) return $("zone").checked ? `Zone 1 is gone and all ${all} parts work, because each one also runs in two other zones.` : `All ${all} parts work. Switch something off.`;
    // The size of the damage.
    const size = `The failure reaches ${down + wrong + old} of ${all} parts: ${down} stopped, ${wrong} healthy but wrong, ${old} old or limited.`;
    // The advice depends on the kind of damage.
    const advice = wrong ? " More zones do not help here, and monitors of availability stay green. Roll the release back, then run the wrong parts again from top to bottom." : " Press Repair and bring the parts back.";
    // Both sentences together.
    return size + advice;
  }

  // One click on a card.
  function press(part) {
    // The reader is still breaking things.
    if (!running) {
      // A second click brings the part back.
      if (!off.delete(part.name)) off.add(part.name);
      // Show the new reach.
      draw();
      // The rest is for the repair.
      return;
    }
    // This part does not need a start.
    if (running.has(part.name)) return draw(`The ${part.name} runs already.`);
    // The needs that are still missing.
    const missing = part.needs.filter((need) => !running.has(need));
    // The start fails.
    if (missing.length) {
      // Each failure costs minutes in real life.
      wasted += 1;
      // Say what to start first.
      return draw(`Wasted start number ${wasted}: the ${part.name} needs the ${missing.join(" and the ")} first.`);
    }
    // The part runs and can carry others.
    running.add(part.name);
    // How many are still missing.
    const left = maps[name].parts.length - running.size;
    // The best result is always zero.
    return draw(left ? `The ${part.name} runs. ${left} to go.` : `Everything runs, with ${wasted} wasted start${wasted === 1 ? "" : "s"}. The best order has none.`);
  }

  // From breaking to repairing.
  $("repair").addEventListener("click", () => {
    // Only stopped parts have to start.
    const state = current();
    // Wrong and old parts still run.
    const stopped = maps[name].parts.filter((part) => state[part.name] === "down").length;
    // Without a stopped part there is nothing to start.
    if (!stopped) return draw("No part is stopped, so there is nothing to start. Switch something off first.");
    // The parts that survived.
    running = new Set(maps[name].parts.map((part) => part.name).filter((one) => state[one] !== "down"));
    // A new count for a new repair.
    wasted = 0;
    // Tell the reader that the clicks have a new meaning.
    return draw(`The cause is gone and ${stopped} parts are stopped. Click them in the order in which you would start them.`);
  });
  // For the reader who wants the answer.
  $("order").addEventListener("click", () => {
    // Only stopped parts have to start.
    const state = current();
    // Needs first, stopped parts only.
    const order = recoveryOrder(maps[name], state).filter((one) => state[one] === "down");
    // The same parts from the customer down, as people do under pressure.
    const wrongWay = replay(maps[name], state, [...order].reverse());
    // Nothing to order.
    draw(order.length ? `${order.join(", then ")}. This order has no wasted start; from the last to the first it has ${wrongWay}.` : "No part is stopped, so there is no order to follow.");
  });

  // Back to a healthy architecture.
  function reset() {
    // No part is switched off.
    off = new Set();
    // The clicks break things again.
    running = null;
    // No failure is active.
    for (const id of ["zone", "spread", "wrong"]) $(id).checked = false;
    // New cards for the chosen map.
    build();
  }

  // One choice per architecture.
  for (const one of Object.keys(maps)) {
    // The label makes the text react as well.
    const label = document.createElement("label");
    // Only one can be chosen.
    const input = Object.assign(document.createElement("input"), { type: "radio", name: "sim-map", checked: one === name });
    // Another architecture starts healthy.
    input.addEventListener("change", () => { name = one; reset(); });
    // The circle comes before the words.
    label.append(input, ` ${one}`);
    // In the order of the file.
    $("maps").append(label);
  }
  // A new failure ends a repair, because the old order means nothing then.
  for (const id of ["zone", "spread", "wrong"]) $(id).addEventListener("change", () => { running = null; draw(); });
  // Only the names of the services change.
  for (const input of document.querySelectorAll("[name=sim-cloud]")) input.addEventListener("change", () => draw());
  // A way back.
  $("reset").addEventListener("click", reset);
  // The browser moves the cards when the width changes, so the lines must follow.
  new ResizeObserver(() => lines(current())).observe($("board"));
  // The first picture shows a lost zone, because a healthy map teaches nothing.
  reset();
  // The usual first failure.
  $("zone").checked = true;
  // Show its reach.
  draw();
})();
