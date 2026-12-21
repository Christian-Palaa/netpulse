"use strict"

const el = id => document.getElementById(id)
const labels = {
  rotta: "Computer",
  gateway: "Router",
  internet: "Internet",
  dns: "DNS",
  web: "Web"
}

function node(tag, text, className = "") {
  const item = document.createElement(tag)
  item.textContent = text
  item.className = className
  return item
}

function time(ms) {
  return ms == null ? "—" :
    `${ms.toLocaleString("it-IT", {
      maximumFractionDigits: 1
    })} ms`
}

function render(data) {
  const diagnosis = data.diagnosi

  el("network").replaceChildren()
  el("tests").replaceChildren()

  for (const [key, name] of Object.entries(labels)) {
    const test = data.prove[key]
    const state = test.ok === null ? "skip" : test.ok ? "good" : "bad"
    const symbol = test.ok === null ? "–" : test.ok ? "✓" : "×"
    const status = test.ok === null ? "Saltata" : test.ok ? "OK" : "Fallita"

    const point = node("li", "",
      diagnosis.punto === key ? "focus" : "")

    const indicator = node("span", symbol, `indicator ${state}`)
    indicator.setAttribute("aria-label", status)
    point.append(
      indicator,
      node("strong", name),
      node("small", test.ms == null ? status : time(test.ms))
    )
    el("network").append(point)

    const row = node("div", "", "row")
    row.append(
      node("strong", name),
      node("span", status, state),
      node("code", test.dettaglio || "—"),
      node("span", time(test.ms))
    )
    el("tests").append(row)
  }

  el("confidence").textContent =
    `${data.simulazione ? "SIMULAZIONE" : "RETE REALE"} · ` +
    `ATTENDIBILITÀ ${diagnosis.certezza.toUpperCase()}`

  el("result").textContent = diagnosis.titolo
  el("action").textContent = diagnosis.azione
  el("time").textContent =
    new Date(data.ora).toLocaleTimeString("it-IT")
}

function explainMode() {
  const simulated = Boolean(el("scenario").value)
  el("mode").textContent = simulated
    ? "Dati simulati. Nessuna sonda di rete viene avviata."
    : "La diagnosi reale contatta 1.1.1.1, 9.9.9.9 e " +
      "connectivitycheck.gstatic.com e prova il router locale."
}

async function run() {
  const scenario = el("scenario").value
  const url = scenario
    ? "/api/stato?scenario=" + encodeURIComponent(scenario)
    : "/api/stato"

  el("run").disabled = true
  el("scenario").disabled = true
  el("network").replaceChildren()
  el("tests").replaceChildren()
  el("confidence").textContent = ""
  el("time").textContent = ""
  el("result").textContent = "Diagnosi in corso…"
  el("action").textContent = ""

  try {
    const response = await fetch(url, {
      cache: "no-store",
      signal: AbortSignal.timeout(20000)
    })
    if (!response.ok) throw Error()
    render(await response.json())
  } catch {
    el("result").textContent = "Diagnosi non disponibile"
    el("action").textContent =
      "Controlla che il server locale sia attivo e riprova."
  } finally {
    el("run").disabled = false
    el("scenario").disabled = false
  }
}

function theme(dark) {
  document.documentElement.dataset.theme = dark ? "dark" : "light"
  el("theme").textContent = dark ? "Chiaro" : "Scuro"
}

theme(matchMedia("(prefers-color-scheme: dark)").matches)
el("theme").onclick = () =>
  theme(document.documentElement.dataset.theme !== "dark")

el("scenario").onchange = () => {
  explainMode()
  if (el("scenario").value) {
    run()
  } else {
    el("network").replaceChildren()
    el("tests").replaceChildren()
    el("confidence").textContent = ""
    el("time").textContent = ""
    el("result").textContent = "Pronto per la diagnosi reale"
    el("action").textContent = "Premi Esegui diagnosi per iniziare."
  }
}

el("run").onclick = run
explainMode()
run()
