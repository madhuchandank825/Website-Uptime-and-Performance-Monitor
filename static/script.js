const $ = (id) => document.getElementById(id);
let chart;

function format(value) {
  return value === null || value === undefined ? "—" : Number(value).toFixed(2);
}

function createChart() {
  const context = $("latencyChart").getContext("2d");
  chart = new Chart(context, {
    type: "line",
    data: { labels: [], datasets: [{
      label: "Latency (ms)", data: [], borderColor: "#56d7e8",
      backgroundColor: "rgba(86,215,232,.12)", fill: true,
      tension: .35, pointRadius: 2, pointHoverRadius: 5, spanGaps: false
    }]},
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: "#91a1bd", maxTicksLimit: 8 }, grid: { display: false } },
        y: { beginAtZero: true, ticks: { color: "#91a1bd" }, grid: { color: "rgba(145,161,189,.12)" } }
      }
    }
  });
}

function renderHistory(items) {
  const body = $("history-body");
  if (!items.length) {
    body.innerHTML = '<tr><td colspan="5" class="empty">No monitoring records yet.</td></tr>';
    return;
  }
  body.innerHTML = items.slice().reverse().slice(0, 12).map(item => {
    const time = new Date(item.checked_at).toLocaleTimeString();
    const latency = item.latency_ms === null ? "—" : `${format(item.latency_ms)} ms`;
    const statusClass = item.status === "Online" ? "online" : "offline";
    return `<tr><td>${time}</td><td>${item.host}</td><td>${latency}</td><td class="${statusClass}">${item.status}</td><td>${item.method}</td></tr>`;
  }).join("");
}

async function updateDashboard() {
  try {
    const response = await fetch("/api/monitor", { cache: "no-store" });
    if (!response.ok) throw new Error("Monitoring request failed");
    const data = await response.json();

    $("status").textContent = data.status;
    $("status").className = `big-value ${data.status === "Online" ? "status-online" : "status-offline"}`;
    $("method").textContent = `Probe method: ${data.method}`;
    $("latency").textContent = format(data.latency);
    $("loss").textContent = format(data.packet_loss);
    $("average").textContent = format(data.average);
    $("minimum").textContent = `${format(data.minimum)} ms`;
    $("maximum").textContent = `${format(data.maximum)} ms`;
    $("sample-count").textContent = data.sample_count;
    $("success-count").textContent = data.history.filter(x => x.latency_ms !== null).length;
    $("last-updated").textContent = new Date(data.checked_at).toLocaleTimeString();
    $("target").textContent = `${data.host}:${data.port}`;

    const items = data.history;
    chart.data.labels = items.map(x => new Date(x.checked_at).toLocaleTimeString());
    chart.data.datasets[0].data = items.map(x => x.latency_ms);
    chart.update();
    renderHistory(items);
  } catch (error) {
    $("status").textContent = "Unavailable";
    $("status").className = "big-value status-offline";
    $("method").textContent = "Unable to reach monitoring API";
  }
}

createChart();
updateDashboard();
setInterval(updateDashboard, 5000);
