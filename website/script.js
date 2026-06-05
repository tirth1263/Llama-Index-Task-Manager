const configs = {
  duration: {
    fields: [
      { name: "start", label: "Start time", value: "09:00", type: "text" },
      { name: "end", label: "End time", value: "17:00", type: "text" },
    ],
  },
  estimate: {
    fields: [
      { name: "tasks", label: "Tasks", value: "3", type: "number", min: "1" },
      { name: "minutes", label: "Minutes per task", value: "45", type: "number", min: "1" },
      { name: "start", label: "Start time", value: "09:00", type: "text" },
      { name: "buffer", label: "Buffer minutes", value: "0", type: "number", min: "0" },
    ],
  },
  productivity: {
    fields: [
      { name: "tasks", label: "Completed tasks", value: "8", type: "number", min: "0" },
      { name: "start", label: "Start time", value: "09:00", type: "text" },
      { name: "end", label: "End time", value: "17:00", type: "text" },
    ],
  },
};

const modeButtons = [...document.querySelectorAll(".mode-button")];
const fieldGrid = document.querySelector("#field-grid");
const form = document.querySelector("#task-form");
const resultText = document.querySelector("#result-text");
const templateButtons = [...document.querySelectorAll(".template-button")];
const canvas = document.querySelector("#assistant-canvas");
const ctx = canvas.getContext("2d");

let currentMode = "duration";
let animationValue = 8;

function parseTime(value) {
  const cleaned = value.trim().toUpperCase();
  const meridianMatch = cleaned.match(/^(\d{1,2})(?::(\d{2}))?\s*(AM|PM)$/);
  const timeMatch = cleaned.match(/^(\d{1,2}):(\d{2})$/);

  let hours;
  let minutes;

  if (meridianMatch) {
    hours = Number(meridianMatch[1]);
    minutes = Number(meridianMatch[2] || 0);
    if (meridianMatch[3] === "PM" && hours !== 12) hours += 12;
    if (meridianMatch[3] === "AM" && hours === 12) hours = 0;
  } else if (timeMatch) {
    hours = Number(timeMatch[1]);
    minutes = Number(timeMatch[2]);
  } else {
    throw new Error("Use a time like 09:00 or 5:30 PM.");
  }

  if (hours > 23 || minutes > 59) {
    throw new Error("Use a valid clock time.");
  }

  return hours * 60 + minutes;
}

function formatDuration(totalMinutes) {
  const rounded = Math.round(totalMinutes);
  const hours = Math.floor(rounded / 60);
  const minutes = rounded % 60;
  const parts = [];

  if (hours) parts.push(`${hours} hour${hours === 1 ? "" : "s"}`);
  if (minutes || !parts.length) parts.push(`${minutes} minute${minutes === 1 ? "" : "s"}`);

  return parts.join(" ");
}

function formatClock(totalMinutes) {
  const wrapped = ((Math.round(totalMinutes) % 1440) + 1440) % 1440;
  const hours = Math.floor(wrapped / 60);
  const minutes = wrapped % 60;
  return `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}`;
}

function readValues() {
  return Object.fromEntries(
    [...fieldGrid.querySelectorAll("input")].map((input) => [input.name, input.value])
  );
}

function calculate(values) {
  if (currentMode === "duration") {
    const start = parseTime(values.start);
    let end = parseTime(values.end);
    if (end < start) end += 1440;
    const minutes = end - start;
    animationValue = Math.max(1, minutes / 60);
    return `Duration between ${values.start} and ${values.end}: ${formatDuration(minutes)} (${minutes} minutes).`;
  }

  if (currentMode === "estimate") {
    const tasks = Number(values.tasks);
    const minutesPerTask = Number(values.minutes);
    const buffer = Number(values.buffer || 0);

    if (tasks <= 0 || minutesPerTask <= 0 || buffer < 0) {
      throw new Error("Use positive task and minute values.");
    }

    const total = tasks * minutesPerTask + buffer;
    const finish = formatClock(parseTime(values.start) + total);
    animationValue = Math.max(1, total / 60);
    return `${tasks} tasks at ${minutesPerTask} minutes each will take ${formatDuration(total)}. Starting at ${values.start}, expected finish is ${finish}.`;
  }

  const tasks = Number(values.tasks);
  const start = parseTime(values.start);
  let end = parseTime(values.end);
  if (end < start) end += 1440;
  const minutes = end - start;

  if (tasks < 0 || minutes <= 0) {
    throw new Error("Use a valid task count and work session.");
  }

  const hours = minutes / 60;
  const rate = tasks / hours;
  const pace = tasks === 0 ? "No completed tasks yet." : `Average pace is ${Math.round(minutes / tasks)} minutes per task.`;
  animationValue = Math.max(1, rate * 6);
  return `Productivity rate: ${rate.toFixed(2)} tasks/hour over ${formatDuration(minutes)}. ${pace}`;
}

function renderFields() {
  fieldGrid.innerHTML = "";

  for (const field of configs[currentMode].fields) {
    const wrapper = document.createElement("div");
    wrapper.className = "field";

    const label = document.createElement("label");
    label.htmlFor = field.name;
    label.textContent = field.label;

    const input = document.createElement("input");
    input.id = field.name;
    input.name = field.name;
    input.type = field.type;
    input.value = field.value;
    if (field.min) input.min = field.min;

    wrapper.append(label, input);
    fieldGrid.append(wrapper);
  }
}

function setMode(mode) {
  currentMode = mode;
  modeButtons.forEach((button) => {
    button.classList.toggle("is-active", button.dataset.mode === mode);
  });
  renderFields();
  updateResult();
}

function updateResult() {
  try {
    resultText.textContent = calculate(readValues());
  } catch (error) {
    resultText.textContent = error.message;
  }
}

modeButtons.forEach((button) => {
  button.addEventListener("click", () => setMode(button.dataset.mode));
});

templateButtons.forEach((button) => {
  button.addEventListener("click", () => setMode(button.dataset.template));
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  updateResult();
});

form.addEventListener("input", updateResult);

function drawDashboard(time) {
  const width = canvas.width;
  const height = canvas.height;
  ctx.clearRect(0, 0, width, height);

  ctx.fillStyle = "#f1f5f7";
  ctx.fillRect(0, 0, width, height);

  ctx.strokeStyle = "#d6e0e4";
  ctx.lineWidth = 2;
  for (let x = 60; x < width; x += 86) {
    ctx.beginPath();
    ctx.moveTo(x, 54);
    ctx.lineTo(x, height - 32);
    ctx.stroke();
  }

  const bars = [0.35, 0.62, 0.48, 0.78, 0.54, 0.88, 0.68];
  bars.forEach((bar, index) => {
    const pulse = Math.sin(time / 700 + index) * 0.05;
    const barHeight = (bar + pulse) * 150;
    const x = 74 + index * 82;
    const y = 218 - barHeight;
    ctx.fillStyle = index % 3 === 0 ? "#087f78" : index % 3 === 1 ? "#c77905" : "#c84f3f";
    ctx.fillRect(x, y, 34, barHeight);
  });

  ctx.strokeStyle = "#172026";
  ctx.lineWidth = 4;
  ctx.beginPath();
  for (let index = 0; index < 6; index += 1) {
    const x = 72 + index * 96;
    const y = 272 - Math.sin(time / 580 + index * 0.7) * 22 - animationValue * 3;
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.stroke();

  ctx.fillStyle = "#20272d";
  ctx.fillRect(46, 284, width - 92, 48);
  ctx.fillStyle = "#d9f1ee";
  ctx.fillRect(70, 304, Math.min(width - 150, 110 + animationValue * 18), 8);
  ctx.fillStyle = "#c77905";
  ctx.fillRect(70, 318, Math.min(width - 210, 70 + animationValue * 12), 6);

  requestAnimationFrame(drawDashboard);
}

renderFields();
updateResult();
requestAnimationFrame(drawDashboard);
