const fleetScenarios = {
  baseline: {
    utilisation: "84.6%", utilisationNote: "Healthy operating range", gap: "7", demandNote: "Bookings need vehicles",
    risk: "$1.4k", riskNote: "Next six hours", priority: "PRIORITY 2",
    decision: "Move <strong>6 SUVs</strong> from CBD to Airport before 16:30.",
    coverage: "+5", protected: "+$980", confidence: "91%",
    reason: "Airport demand is rising while CBD has surplus SUVs. The transfer preserves service coverage without creating a second shortage.",
    zones: { airport: [78, "42 / 54"], cbd: [46, "18 / 39"], suburbs: [61, "25 / 41"] },
  },
  flight: {
    utilisation: "92.8%", utilisationNote: "Capacity pressure detected", gap: "23", demandNote: "Flight arrivals concentrated",
    risk: "$5.8k", riskNote: "Next three hours", priority: "PRIORITY 1",
    decision: "Stage <strong>14 vehicles</strong> at Airport and extend the turnaround team.",
    coverage: "+18", protected: "+$4.6k", confidence: "95%",
    reason: "Two delayed flights now land within 35 minutes. Airport demand exceeds local supply; CBD and Suburbs can release vehicles without falling below their safety buffers.",
    zones: { airport: [96, "67 / 70"], cbd: [38, "14 / 37"], suburbs: [49, "19 / 39"] },
  },
  weekend: {
    utilisation: "88.1%", utilisationNote: "High but manageable", gap: "15", demandNote: "SUV demand leads the gap",
    risk: "$3.2k", riskNote: "Saturday forecast", priority: "PRIORITY 2",
    decision: "Rebalance <strong>9 SUVs</strong> to Suburbs before Saturday 08:00.",
    coverage: "+11", protected: "+$2.4k", confidence: "88%",
    reason: "Weekend family bookings shift demand toward suburban SUVs. Moving idle CBD stock early avoids premium-category substitutions and overtime transfers.",
    zones: { airport: [69, "36 / 52"], cbd: [42, "16 / 38"], suburbs: [91, "48 / 53"] },
  },
};

function renderFleetScenario(name) {
  const next = fleetScenarios[name];
  if (!next) return;
  document.querySelector("#utilisation").textContent = next.utilisation;
  document.querySelector("#utilisation-note").textContent = next.utilisationNote;
  document.querySelector("#demand-gap").textContent = next.gap;
  document.querySelector("#demand-note").textContent = next.demandNote;
  document.querySelector("#revenue-risk").textContent = next.risk;
  document.querySelector("#risk-note").textContent = next.riskNote;
  document.querySelector("#decision-priority").textContent = next.priority;
  document.querySelector("#decision-text").innerHTML = next.decision;
  document.querySelector("#impact-coverage").textContent = next.coverage;
  document.querySelector("#impact-revenue").textContent = next.protected;
  document.querySelector("#impact-confidence").textContent = next.confidence;
  document.querySelector("#decision-reason").textContent = next.reason;
  Object.entries(next.zones).forEach(([zone, [pressure, count]]) => {
    document.querySelector(`#${zone}-pressure`).style.width = `${pressure}%`;
    document.querySelector(`#${zone}-count`).textContent = count;
  });
  document.querySelectorAll(".scenario-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.scenario === name);
  });
}

document.querySelectorAll(".scenario-button").forEach((button) => {
  button.addEventListener("click", () => renderFleetScenario(button.dataset.scenario));
});

const observer = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible");
        observer.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.12 }
);
document.querySelectorAll(".reveal").forEach((element) => observer.observe(element));

const menuButton = document.querySelector(".menu-button");
const nav = document.querySelector(".site-header nav");
menuButton?.addEventListener("click", () => {
  const open = nav.classList.toggle("open");
  menuButton.setAttribute("aria-expanded", String(open));
});
nav?.querySelectorAll("a").forEach((link) =>
  link.addEventListener("click", () => {
    nav.classList.remove("open");
    menuButton?.setAttribute("aria-expanded", "false");
  })
);
