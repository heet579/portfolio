const evidenceIndex = [
  {
    topic: "Governing law", keywords: ["law", "govern", "jurisdiction", "state law", "construed"], confidence: 97,
    answer: "The distributor agreement is construed according to the laws of the State of Illinois.",
    evidence: [{ title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_evidence_governing_law", text: "This Agreement is to be construed according to the laws of the State of Illinois." }]
  },
  {
    topic: "Payment obligations", keywords: ["pay", "payment", "letter of credit", "invoice", "amount due", "obligation"], confidence: 93,
    answer: "The buyer must open an irrevocable letter of credit within 30 days of signing for 100% of the contract value. A separate distributor agreement requires full and prompt payment of all sums due.",
    evidence: [
      { title: "Supply Agreement", chunk: "contract_9cabb4c19333_chunk_0002", text: "The Buyer shall open an irrevocable letter of credit with the bank within 30 days after signing the contract … for 100% value of the total contract value." },
      { title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_chunk_0015", text: "Either party may terminate … upon the Distributor's failure to make full and prompt payment to the Company of all sums due and owing to it." }
    ]
  },
  {
    topic: "Termination", keywords: ["terminat", "end agreement", "cancel", "notice to end", "without cause"], confidence: 96,
    answer: "One retrieved agreement permits termination on 30 days' written notice for payment failure or uncured material default. Another permits either party to terminate without cause on 30 days' written notice.",
    evidence: [
      { title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_chunk_0015", text: "Either party may terminate this Agreement upon 30 days prior written notice … [for] failure to make full and prompt payment … or default in the performance of any material obligations." },
      { title: "Commercial Agreement", chunk: "contract_233d1fa749b3_evidence_termination", text: "Either party may terminate this Agreement without cause at any time effective upon thirty (30) days' written notice." }
    ]
  },
  {
    topic: "Assignment", keywords: ["assign", "assignment", "transfer agreement", "consent to transfer"], confidence: 98,
    answer: "The distributor may not assign the agreement or its rights without the company's prior written consent, which may not be unreasonably withheld.",
    evidence: [{ title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_evidence_assignment", text: "No assignment of this Agreement or any right accruing hereunder shall be made by the Distributor … without the prior written consent of the Company, which consent shall not be unreasonably withheld." }]
  },
  {
    topic: "Insurance", keywords: ["insurance", "insured", "policy", "coverage"], confidence: 98,
    answer: "The company must carry a reasonable amount of product-liability insurance and name the distributor as an additional insured.",
    evidence: [{ title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_evidence_insurance", text: "Company will carry a reasonable amount of product liability insurance … and will name the Distributor as an additional insured under that policy." }]
  },
  {
    topic: "Renewal", keywords: ["renew", "renewal", "extend term", "additional term"], confidence: 98,
    answer: "If the distributor complies with the agreement, it renews annually for one-year terms for up to ten additional years on the same terms and conditions.",
    evidence: [{ title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_evidence_renewal", text: "If Distributor complies with all of the terms … the Agreement shall be renewable on an annual basis for one (1) year terms for up to another ten (10) years." }]
  },
  {
    topic: "Exclusivity", keywords: ["exclusive", "exclusivity", "competitor", "other supplier", "sole distributor"], confidence: 96,
    answer: "The distributor is restricted from ordering or purchasing products from any source other than the company.",
    evidence: [{ title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_evidence_exclusivity", text: "The Distributor shall not order or purchase Products from any source other than the Company." }]
  },
  {
    topic: "Liability cap", keywords: ["liability", "cap", "damages", "limitation", "limited liability"], confidence: 94,
    answer: "The retrieved clause limits each party's annual total liability to the greater of a redacted euro amount or a redacted percentage of payments due in that contract year.",
    evidence: [{ title: "Distribution Agreement", chunk: "contract_056b379a3e7e_evidence_liability_cap", text: "Each party's total liability … arising in any Contract Year is limited to the greater of: (a) [ * ] Euros … and (b) [ * ]% of the total payment due to the Distributor." }]
  },
  {
    topic: "Audit rights", keywords: ["audit", "inspect records", "books and records", "compliance records"], confidence: 97,
    answer: "Google may audit the distributor's relevant records during the term and for a redacted period afterward to confirm compliance.",
    evidence: [{ title: "Distribution Agreement", chunk: "contract_056b379a3e7e_evidence_audit", text: "During the Term, and for a period of [ * ] thereafter, Google may audit Distributor's relevant records to confirm Distributor's compliance with this Agreement." }]
  },
  {
    topic: "Minimum commitment", keywords: ["minimum", "commitment", "purchase order", "quota", "minimum purchase"], confidence: 99,
    answer: "The distributor must place a minimum $250,000 purchase order by the first of each month during a twelve-month period.",
    evidence: [{ title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_evidence_minimum_commitment", text: "A minimum of a $250,000.00 purchase order must be received by Company by the first of each month for a total (12) month period." }]
  },
  {
    topic: "Agreement date", keywords: ["agreement date", "signed", "execution date", "when was", "contract date"], confidence: 99,
    answer: "The distributor agreement is dated 7 September 1999.",
    evidence: [{ title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_evidence_agreement_date", text: "7th day of September, 1999." }]
  },
  {
    topic: "Parties", keywords: ["parties", "party", "who signed", "counterparty", "company names"], confidence: 98,
    answer: "The named parties include Electric City Corp. and Electric City of Illinois L.L.C., referred to as the Company and Distributor.",
    evidence: [{ title: "Distributor Agreement", chunk: "contract_dd3f61410cbf_evidence_parties", text: "Electric City Corp. … Electric City of Illinois L.L.C. … Company … Distributor" }]
  },
  {
    topic: "Non-compete", keywords: ["non-compete", "noncompete", "competition", "competitor", "competitive product"], confidence: 92,
    answer: "The retrieved endorsement clause prohibits the consultant from wearing, using, holding, or otherwise associating with a competitor's product when endorsing a non-competitive product.",
    evidence: [{ title: "Endorsement Agreement", chunk: "contract_4f3cc0589ad7_evidence_non_compete", text: "When endorsing a non-competitive product, under no circumstances shall CONSULTANT wear, play, use, hold or in any way be associated with an ADAMS GOLF competitor's Product." }]
  }
];

const query = document.querySelector("#query");
const answer = document.querySelector("#answer");
const evidence = document.querySelector("#evidence");
const count = document.querySelector("#source-count");
const confidence = document.querySelector("#confidence");
const confidenceBar = document.querySelector("#confidence-bar");
const mode = document.querySelector("#mode");

function scoreCase(item, value) {
  const normalized = value.toLowerCase().replace(/[^a-z0-9$\s-]/g, " ");
  return item.keywords.reduce((score, keyword) => score + (normalized.includes(keyword) ? keyword.length + 4 : 0), 0);
}

function selectCase(value) {
  const ranked = evidenceIndex.map(item => ({ item, score: scoreCase(item, value) })).sort((a, b) => b.score - a.score);
  return ranked[0]?.score > 0 ? ranked[0].item : null;
}

function escapeHtml(value) {
  return value.replace(/[&<>"]/g, character => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[character]));
}

function render(value) {
  const cleaned = value.trim();
  if (!cleaned) {
    answer.textContent = "Enter a contract question to search the verified evidence index.";
    evidence.innerHTML = '<p class="empty-evidence">No question submitted.</p>';
    count.textContent = "0 CHUNKS";
    confidence.textContent = "—";
    confidenceBar.style.width = "0";
    return;
  }
  const result = selectCase(cleaned);
  if (!result) {
    answer.textContent = "Insufficient indexed evidence for this question. Try asking about parties, dates, governing law, payment, renewal, termination, exclusivity, assignment, liability, insurance, audit rights, minimum commitments or non-compete restrictions.";
    evidence.innerHTML = `<p class="empty-evidence">No verified excerpt matched “${escapeHtml(cleaned)}”. The demo does not guess or use outside knowledge.</p>`;
    count.textContent = "0 CHUNKS";
    confidence.textContent = "N/A";
    confidenceBar.style.width = "0";
    mode.textContent = "INSUFFICIENT EVIDENCE";
    return;
  }
  answer.textContent = result.answer;
  count.textContent = `${result.evidence.length} ${result.evidence.length === 1 ? "CHUNK" : "CHUNKS"}`;
  confidence.textContent = `${result.confidence}%`;
  confidenceBar.style.width = `${result.confidence}%`;
  mode.textContent = `VERIFIED INDEX · ${result.topic.toUpperCase()}`;
  evidence.innerHTML = result.evidence.map(item => `<article class="evidence-item"><b>${escapeHtml(item.title)}</b><code>${escapeHtml(item.chunk)}</code><p>${escapeHtml(item.text)}</p></article>`).join("");
}

document.querySelector("#search").addEventListener("click", () => render(query.value));
query.addEventListener("keydown", event => { if (event.key === "Enter") render(query.value); });
document.querySelectorAll("[data-query]").forEach(button => button.addEventListener("click", () => { query.value = button.dataset.query; render(query.value); }));

const insightViews = {
  common: {
    title: "Most prevalent clause signals",
    headline: "Core contract metadata is highly recoverable.",
    copy: "Agreement dates, governing law and expiration terms appear in most contracts, making them strong starting points for retrieval evaluation.",
    bars: [["Agreement date", 92.1], ["Governing law", 85.7], ["Expiration date", 80.9], ["Effective date", 76.4], ["Anti-assignment", 73.5]]
  },
  risk: {
    title: "Selected risk-provision coverage",
    headline: "Risk clauses require category-aware retrieval.",
    copy: "Liability caps appear in 54.0% of contracts, while audit rights and termination-for-convenience clauses occur in fewer than half. A single generic search strategy will underrepresent these provisions.",
    bars: [["Liability cap", 54.0], ["Audit rights", 42.0], ["Termination convenience", 35.8], ["Insurance", 32.6], ["Non-compete", 23.4]]
  },
  rare: {
    title: "Rare clause signals",
    headline: "Rare provisions are the harder retrieval test.",
    copy: "Source-code escrow, price restrictions and most-favoured-nation terms occur in small minorities of contracts. Evaluation should stratify by category rather than rely only on aggregate accuracy.",
    bars: [["Source code escrow", 2.6], ["Price restrictions", 2.9], ["Most favoured nation", 5.5], ["No-solicit customers", 6.7], ["Joint IP ownership", 9.0]]
  }
};

function renderInsights(viewName) {
  const view = insightViews[viewName];
  document.querySelector("#chart-title").textContent = view.title;
  document.querySelector("#insight-headline").textContent = view.headline;
  document.querySelector("#insight-copy").textContent = view.copy;
  document.querySelector("#clause-bars").innerHTML = view.bars.map(([label, value]) => `
    <div class="clause-bar"><div><span>${escapeHtml(label)}</span><b>${value.toFixed(1)}%</b></div><i><em style="width:${value}%"></em></i></div>`).join("");
  document.querySelectorAll(".insight-filter").forEach(button => button.classList.toggle("active", button.dataset.view === viewName));
}

document.querySelectorAll(".insight-filter").forEach(button => button.addEventListener("click", () => renderInsights(button.dataset.view)));
render(query.value);
renderInsights("common");
