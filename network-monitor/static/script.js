const ctx = document.getElementById("latencyChart");

const chart = new Chart(ctx, {
    type: "line",
    data: {
        labels: [],
        datasets: [{
            label: "Latency (ms)",
            data: [],
            borderColor: "#38bdf8",
            backgroundColor: "rgba(56,189,248,0.15)",
            fill: true,
            tension: 0.3,
            spanGaps: false
        }]
    },
    options: {
        responsive: true,
        scales: {
            x: { ticks: { color: "white" } },
            y: {
                beginAtZero: true,
                ticks: { color: "white" },
                title: {
                    display: true,
                    text: "Latency (ms)",
                    color: "white"
                }
            }
        },
        plugins: {
            legend: { labels: { color: "white" } }
        }
    }
});

async function updateDashboard() {
    try {
        const response = await fetch("/api/monitor");
        if (!response.ok) {
            throw new Error("Server returned " + response.status);
        }

        const data = await response.json();

        const status = document.getElementById("status");
        status.textContent = data.status;
        status.className = data.status.toLowerCase();

        document.getElementById("latency").textContent =
            data.latency !== null ? data.latency + " ms" : "-- ms";
        document.getElementById("loss").textContent =
            data.packet_loss + " %";
        document.getElementById("average").textContent =
            data.average !== null ? data.average + " ms" : "-- ms";
        document.getElementById("minimum").textContent =
            data.minimum !== null ? data.minimum + " ms" : "-- ms";
        document.getElementById("maximum").textContent =
            data.maximum !== null ? data.maximum + " ms" : "-- ms";

        chart.data.labels = data.history.map(item => item.time);
        chart.data.datasets[0].data =
            data.history.map(item => item.latency);
        chart.update();

        document.getElementById("updated").textContent =
            "Last updated: " + new Date().toLocaleTimeString();
    } catch (error) {
        document.getElementById("updated").textContent =
            "Unable to connect to monitoring server. Check the Flask terminal.";
    }
}

updateDashboard();
setInterval(updateDashboard, 2000);
