// The front end of the web application lab.
// What it does: sends orders with a key, repeats them with the same key, and draws the state.
// Who calls it: index.html loads it once. What it returns: nothing; it changes the page.
//
//   click -> buy(key) -> POST /api/orders -> 202: done
//               ^                         -> 503 or no answer: wait, same key again
//               +-------------------------------+

// Strict mode turns silent mistakes into errors.
"use strict";

// Short name, because the page is full of small parts.
const $ = (id) => document.getElementById(id);
// The patience of a customer: thirty attempts, one second apart.
const ATTEMPTS = 30;

// The log shows the newest line first, and never more than twelve.
function log(text) {
  // An element of its own for each line.
  const line = document.createElement("li");
  // textContent never runs what a server sends.
  line.textContent = text;
  // Newest on top.
  $("log").prepend(line);
  // Old lines leave, so the page does not grow for ever.
  while ($("log").children.length > 12) $("log").lastChild.remove();
}

// One place for all requests, so that each has the same headers.
function post(address, body, key) {
  // The server refuses everything that is not JSON.
  const headers = { "Content-Type": "application/json" };
  // Only orders have a key.
  if (key) headers["Idempotency-Key"] = key;
  // A silent server must not hold the page for ever.
  return fetch(address, { method: "POST", headers, body: JSON.stringify(body), signal: AbortSignal.timeout(5000) });
}

// The heart of the page: the key is made once and used for every attempt.
async function buy(key) {
  // The loop ends with an answer or with the end of patience.
  for (let attempt = 1; attempt <= ATTEMPTS; attempt += 1) {
    // No answer at all is treated like "not available".
    const answer = await post("/api/orders", { amount: 2500 }, key).catch(() => null);
    // The order exists, once.
    if (answer?.ok) {
      // The number is the same for every repetition.
      const { order } = await answer.json();
      // Tell the customer how long it took.
      log(`Order ${order} accepted after ${attempt} attempt${attempt > 1 ? "s" : ""}.`);
      // The caller shows the number.
      return order;
    }
    // Any other refusal will not change by asking again.
    if (answer && answer.status !== 503) throw new Error((await answer.json()).error);
    // Honest words while the standby takes over.
    $("message").textContent = `Not confirmed yet. Asking again with the same key (attempt ${attempt}).`;
    // A pause, or thirty customers would become a storm.
    await new Promise((done) => setTimeout(done, 1000));
  }
  // The customer must know that the result is open.
  throw new Error("No answer after 30 attempts. The key is kept, so trying later is safe.");
}

// A button calls it with one or more keys.
async function order(keys) {
  // A failure is shown, never hidden in the console.
  try {
    // All at once, as real customers do.
    const numbers = await Promise.all(keys.map(buy));
    // A Set shows that two clicks gave one order.
    $("message").textContent = `Accepted: order ${[...new Set(numbers)].join(", ")}. The payment follows.`;
  // Refused, or out of patience.
  } catch (error) {
    // The words come from the server or from buy().
    $("message").textContent = error.message;
  }
}

// Draws one state; called twice per second.
function draw(state) {
  // Numbers with the same name in the page and in the state.
  for (const name of ["orders", "outbox", "queue", "charges"]) $(name).textContent = state[name];
  // This one is a list.
  $("dead").textContent = state.dead.length;
  // Zero means that nobody can write now.
  $("primary").textContent = state.primary ? `database in zone ${state.primary}` : "standby is taking over";
  // The death of a worker is visible only here.
  $("deaths").textContent = state.deaths ? `${state.deaths} worker${state.deaths > 1 ? "s" : ""} died` : "no worker died";
  // Colour repeats what the numbers say.
  const mark = (card, off, busy) => { $(card).className = off ? "off" : busy ? "busy" : ""; };
  // Off while there is no primary.
  mark("card-orders", !state.primary, false);
  // Busy while messages wait in the database.
  mark("card-outbox", false, state.outbox > 0);
  // Off by its switch, busy with messages in it.
  mark("card-queue", state.faults.queue, state.queue > 0);
  // Off when nobody works.
  mark("card-charges", state.faults.worker, false);
  // A dead letter always needs a person.
  mark("card-dead", state.dead.length > 0, false);
  // The one rule of the lab.
  const broken = state.charges > state.orders;
  // Work that is still on its way is not a fault.
  const open = state.orders - state.paid;
  // Words first, colour second.
  $("verdict").textContent = broken ? "An order was charged twice." : `No order was charged twice. ${open} still to be paid.`;
  // Red only for a broken promise.
  $("verdict").className = broken ? "verdict bad" : "verdict";
  // The server decides the position of the switches.
  for (const box of document.querySelectorAll("[data-fault]")) box.checked = state.faults[box.dataset.fault];
}

// Asks again and again, one question at a time.
async function watch() {
  // A failure must not end the loop.
  try {
    // The whole state in one answer.
    draw(await (await fetch("/api/state", { signal: AbortSignal.timeout(5000) })).json());
  // No answer from the server.
  } catch {
    // The usual reason is Ctrl+C in the terminal.
    $("message").textContent = "The lab does not answer. Is it still running in the terminal?";
  }
  // The next question starts after this answer, so they never pile up.
  setTimeout(watch, 500);
}

// One click, one key.
$("buy").addEventListener("click", () => order([crypto.randomUUID()]));
// Two requests with one key are one purchase.
$("twice").addEventListener("click", () => {
  // Made once, used twice.
  const key = crypto.randomUUID();
  // Tell the reader what to look for.
  log("Two clicks with one key.");
  // Both requests leave at the same moment.
  order([key, key]);
});
// Ten customers, ten keys.
$("ten").addEventListener("click", () => order(Array.from({ length: 10 }, () => crypto.randomUUID())));
// Works once per click.
$("crash").addEventListener("click", async () => {
  // The answer is the state, but watch() will draw it soon.
  await post("/api/faults", { name: "crash" });
  // Without a waiting order there is nobody to kill.
  log("The next worker will die after it charges the card.");
});
// After the repair.
$("redrive").addEventListener("click", async () => {
  // The number tells whether there was anything.
  const { sent } = await (await post("/api/redrive", {})).json();
  // Repair first, or they come back.
  log(`${sent} dead letter${sent === 1 ? "" : "s"} sent again.`);
});
// Every switch works in the same way.
for (const box of document.querySelectorAll("[data-fault]")) {
  // change also fires for the keyboard.
  box.addEventListener("change", async () => {
    // Read before waiting, because draw() may change the box meanwhile.
    const on = box.checked;
    // The server is the owner of the truth.
    draw(await (await post("/api/faults", { name: box.dataset.fault, on })).json());
    // The label is the name of the fault.
    log(`${box.parentElement.querySelector("b").textContent}: ${on ? "on" : "off"}.`);
  });
}
// Start the loop.
watch();
