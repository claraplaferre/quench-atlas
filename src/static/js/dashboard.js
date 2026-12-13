
"use strict";

const COLORS = {
    blue: "#69b9db",
    green: "#69d6a0",
    red: "#ef8282",
    orange: "#e5b46d",
    muted: "#9bafc3",
    grid: "#304052"
};

const LAB_COLORS = {
    "LAB-A": COLORS.blue,
    "LAB-B": COLORS.green
};

const SVG_NS = "http://www.w3.org/2000/svg";

const byId = id => document.getElementById(id);


function format(value, digits = 3) {
    return Number.isFinite(value)
        ? value.toFixed(digits)
        : "N/A";
}


async function fetchJSON(endpoint) {
    const response = await fetch(endpoint);

    if (!response.ok) {
        throw new Error(
            `${endpoint}: HTTP ${response.status}`
        );
    }

    return response.json();
}


function showError(error) {
    const element = byId("error-message");

    element.textContent =
        `Unable to load analytical data: ${error.message}`;

    element.hidden = false;
}


function addRow(tableId, values, className = "") {
    const row = document.createElement("tr");

    row.className = className;

    values.forEach(value => {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.appendChild(cell);
    });

    byId(tableId).appendChild(row);
}


function createSVGElement(parent, tag, attributes, text) {
    const element = document.createElementNS(
        SVG_NS, tag
    );

    Object.entries(attributes).forEach(([key, value]) => {
        element.setAttribute(key, value);
    });

    if (text !== undefined) {
        element.textContent = text;
    }

    parent.appendChild(element);

    return element;
}


function createChart(containerId, options) {
    const container = byId(containerId);

    container.replaceChildren();

    const width = 900;
    const height = options.height || 340;

    const margin = {
        left: 80,
        right: 30,
        top: 25,
        bottom: options.bottom || 60
    };

    let { xMin, xMax, yMin, yMax } = options;

    if (xMax === xMin) {
        xMin -= 0.5;
        xMax += 0.5;
    }

    if (yMax === yMin) {
        yMin -= 0.5;
        yMax += 0.5;
    }

    const sx = x =>
        margin.left +
        (x - xMin) / (xMax - xMin) *
        (width - margin.left - margin.right);

    const sy = y =>
        height - margin.bottom -
        (y - yMin) / (yMax - yMin) *
        (height - margin.top - margin.bottom);

    const svg = createSVGElement(
        container,
        "svg",
        {
            viewBox: `0 0 ${width} ${height}`,
            role: "img",
            "aria-label": options.title
        }
    );

    createSVGElement(svg, "title", {}, options.title);

    const line = (
        x1, y1, x2, y2,
        color = COLORS.grid,
        dash = ""
    ) => createSVGElement(svg, "line", {
        x1: sx(x1),
        y1: sy(y1),
        x2: sx(x2),
        y2: sy(y2),
        stroke: color,
        "stroke-dasharray": dash
    });

    const label = (x, y, text, attrs = {}) =>
        createSVGElement(svg, "text", {
            x,
            y,
            fill: COLORS.muted,
            "font-size": 12,
            ...attrs
        }, text);

    for (let i = 0; i <= 5; i++) {
        const value = yMin + (yMax - yMin) * i / 5;

        line(xMin, value, xMax, value);

        label(
            margin.left - 10,
            sy(value) + 4,
            value.toFixed(options.yDigits ?? 1),
            { "text-anchor": "end" }
        );
    }

    line(xMin, yMin, xMax, yMin, COLORS.muted);
    line(xMin, yMin, xMin, yMax, COLORS.muted);

    const ticks = options.xTicks ||
        Array.from({ length: 5 }, (_, i) =>
            xMin + (xMax - xMin) * i / 4
        );

    ticks.forEach(value => {
        label(
            sx(value),
            height - margin.bottom + 18,
            value.toFixed(options.xDigits ?? 1),
            { "text-anchor": "middle" }
        );
    });

    label(
        width / 2,
        height - 8,
        options.xLabel,
        { "text-anchor": "middle" }
    );

    label(
        17,
        height / 2,
        options.yLabel,
        {
            "text-anchor": "middle",
            transform: `rotate(-90 17 ${height / 2})`
        }
    );

    function point(x, y, color, tooltip) {
        const circle = createSVGElement(
            svg,
            "circle",
            {
                cx: sx(x),
                cy: sy(y),
                r: 4,
                fill: color
            }
        );

        createSVGElement(
            circle, "title", {}, tooltip
        );
    }

    function curve(points, color) {
        createSVGElement(svg, "polyline", {
            points: points.map(
                p => `${sx(p.x)},${sy(p.y)}`
            ).join(" "),
            fill: "none",
            stroke: color,
            "stroke-width": 2
        });
    }

    return { svg, sx, sy, line, label, point, curve };
}


function renderSummary(summary) {
    byId("event-count").textContent =
        summary.experimental_events;

    byId("magnet-count").textContent =
        summary.magnets;

    byId("campaign-count").textContent =
        summary.campaigns;

    byId("completeness").textContent =
        `${format(summary.completeness_pct, 2)}%`;
}


function renderTraining(data) {
    const observations = data.observations;

    if (!observations.length) {
        byId("training-chart").textContent =
            "No experimental observations available.";
        return;
    }

    const fittedCurves = data.models
        .filter(model => model.fit_status === "success")
        .map(model => {
            const campaign = observations.filter(
                row => row.campaign_id === model.campaign_id
            );

            if (!campaign.length) {
                return null;
            }

            const numbers = campaign.map(
                row => row.quench_number
            );

            const min = Math.min(...numbers);
            const max = Math.max(...numbers);

            const points = Array.from(
                { length: 100 },
                (_, i) => {
                    const x = min + (max - min) * i / 99;

                    const y =
                        model.asymptotic_current_ka -
                        model.amplitude_ka *
                        Math.exp(-x / model.tau);

                    return { x, y };
                }
            );

            return { model, points };
        })
        .filter(Boolean);

    const currents = observations.map(
        row => row.quench_current_a / 1000
    );

    fittedCurves.forEach(({ points }) => {
        points.forEach(point => currents.push(point.y));
    });

    const padding = Math.max(
        (Math.max(...currents) - Math.min(...currents)) * 0.1,
        0.1
    );

    const chart = createChart("training-chart", {
        title: `Training curves for ${data.magnet_id}`,
        xMin: 1,
        xMax: Math.max(
            20,
            ...observations.map(row => row.quench_number)
        ),
        yMin: Math.min(...currents) - padding,
        yMax: Math.max(...currents) + padding,
        xTicks: [1, 5, 10, 15, 20],
        xDigits: 0,
        xLabel: "Quench number",
        yLabel: "Quench current (kA)"
    });

    fittedCurves.forEach(({ model, points }) => {
        chart.curve(
            points,
            LAB_COLORS[model.lab_id] || COLORS.muted
        );
    });

    observations.forEach(row => {
        const current = row.quench_current_a / 1000;

        chart.point(
            row.quench_number,
            current,
            LAB_COLORS[row.lab_id] || COLORS.muted,
            `${row.lab_id} | Quench ${row.quench_number} | ` +
            `${format(current)} kA`
        );
    });

    byId("model-table").replaceChildren();

    data.models.forEach(model => {
        const interval =
            `[${format(model.asymptotic_current_ci_lower)}, ` +
            `${format(model.asymptotic_current_ci_upper)}]`;

        addRow("model-table", [
            model.lab_id,
            format(model.asymptotic_current_ka),
            interval,
            format(model.amplitude_ka),
            format(model.tau),
            format(model.rmse),
            format(model.r_squared),
            model.fit_status
        ], model.fit_status === "success" ? "" : "warning");
    });
}


let selectedRequest = 0;


async function loadMagnet(magnetId) {
    const requestId = ++selectedRequest;

    byId("training-chart").textContent =
        "Loading experimental data...";

    byId("model-table").replaceChildren();

    try {
        const data = await fetchJSON(
            `/api/magnets/${encodeURIComponent(magnetId)}`
        );

        if (requestId === selectedRequest) {
            renderTraining(data);
        }

    } catch (error) {
        if (requestId === selectedRequest) {
            byId("training-chart").textContent =
                "Unable to load magnet data.";

            showError(error);
        }
    }
}


function renderAnomalies(results) {
    const count = results.filter(
        row => row.is_anomaly
    ).length;

    byId("anomaly-count").textContent =
        `${count} flagged / ${results.length} evaluated`;

    byId("anomaly-table").replaceChildren();

    if (!results.length) {
        byId("anomaly-chart").textContent =
            "No anomaly results available.";
        return;
    }

    const scores = results.map(
        row => row.modified_z_score
    );

    const limit = Math.max(
        4, ...scores.map(Math.abs)
    ) * 1.1;

    const chart = createChart("anomaly-chart", {
        title: "Modified Z-scores by magnet",
        xMin: -0.5,
        xMax: results.length - 0.5,
        yMin: -limit,
        yMax: limit,
        xTicks: [],
        bottom: 105,
        xLabel: "Magnet ID",
        yLabel: "Modified Z-score"
    });

    chart.line(
        -0.5, 3.5,
        results.length - 0.5, 3.5,
        COLORS.red, "6 4"
    );

    chart.line(
        -0.5, -3.5,
        results.length - 0.5, -3.5,
        COLORS.red, "6 4"
    );

    chart.line(
        -0.5, 0,
        results.length - 0.5, 0,
        COLORS.muted
    );

    results.forEach((row, i) => {
        const score = row.modified_z_score;
        const x = chart.sx(i);
        const y = Math.min(chart.sy(0), chart.sy(score));

        const barWidth =
            (chart.sx(0.5) - chart.sx(-0.5)) * 0.65;

        const bar = createSVGElement(
            chart.svg,
            "rect",
            {
                x: x - barWidth / 2,
                y,
                width: barWidth,
                height: Math.abs(
                    chart.sy(score) - chart.sy(0)
                ),
                fill: row.is_anomaly
                    ? COLORS.red
                    : COLORS.blue
            }
        );

        createSVGElement(
            bar,
            "title",
            {},
            `${row.magnet_id}: ${format(score)}`
        );

        chart.label(
            x,
            250,
            row.magnet_id,
            {
                "text-anchor": "end",
                "font-size": 10,
                transform: `rotate(-60 ${x} 250)`
            }
        );

        addRow("anomaly-table", [
            row.magnet_id,
            format(row.mean_asymptotic_current_ka),
            format(score),
            row.is_anomaly ? "Flagged" : "Not flagged"
        ], row.is_anomaly ? "flagged" : "");
    });
}


function addMetric(container, label, value) {
    const article = document.createElement("article");
    article.className = "metric";

    const name = document.createElement("span");
    name.textContent = label;

    const number = document.createElement("strong");
    number.textContent = value;

    article.append(name, number);
    container.appendChild(article);
}


function renderComparison(data) {
    const summary = data.summary;
    const pairs = data.paired_estimates;

    const container = byId("comparison-metrics");
    container.replaceChildren();

    addMetric(
        container,
        "Complete pairs",
        summary.n_pairs
    );

    addMetric(
        container,
        "Mean difference",
        `${format(summary.mean_difference_ka * 1000, 1)} A`
    );

    addMetric(
        container,
        "Paired t-test p-value",
        format(summary.t_pvalue, 4)
    );

    addMetric(
        container,
        "Cohen's dz",
        format(summary.cohens_dz)
    );

    if (!pairs.length) {
        byId("comparison-chart").textContent =
            "No paired observations available.";
        return;
    }

    const means = pairs.map(
        row => row.mean_current_ka
    );

    const differences = pairs.map(
        row => row.difference_ka * 1000
    );

    const bias = summary.mean_difference_ka * 1000;
    const lower = summary.loa_lower_ka * 1000;
    const upper = summary.loa_upper_ka * 1000;

    const xMin = Math.min(...means) - 0.2;
    const xMax = Math.max(...means) + 0.2;

    const yMin = Math.min(...differences, lower, 0) - 20;
    const yMax = Math.max(...differences, upper, 0) + 20;

    const chart = createChart("comparison-chart", {
        title: "Bland-Altman agreement analysis",
        xMin,
        xMax,
        yMin,
        yMax,
        xLabel: "Mean asymptotic current (kA)",
        yLabel: "Paired difference (A)",
        yDigits: 0
    });

    chart.line(
        xMin, bias, xMax, bias,
        COLORS.orange
    );

    chart.line(
        xMin, lower, xMax, lower,
        COLORS.red, "6 4"
    );

    chart.line(
        xMin, upper, xMax, upper,
        COLORS.red, "6 4"
    );

    chart.line(
        xMin, 0, xMax, 0,
        COLORS.muted, "2 4"
    );

    pairs.forEach(row => {
        chart.point(
            row.mean_current_ka,
            row.difference_ka * 1000,
            COLORS.blue,
            `${row.magnet_id}: ` +
            `${format(row.difference_ka * 1000, 1)} A`
        );
    });

    const inference = summary.t_pvalue < 0.05
        ? "Evidence against a zero mean paired difference."
        : "Insufficient evidence against a zero mean paired difference.";

    byId("statistical-conclusion").textContent =
        `95% confidence interval: ` +
        `[${format(summary.ci_lower_ka * 1000, 1)}, ` +
        `${format(summary.ci_upper_ka * 1000, 1)}] A. ` +
        `Limits of agreement: ` +
        `[${format(lower, 1)}, ${format(upper, 1)}] A. ` +
        inference +
        " Statistical significance does not establish " +
        "engineering relevance.";
}


async function initialiseDashboard() {
    try {
        await fetchJSON("/api/health");

        byId("connection-status").textContent =
            "● Database connected";

        byId("connection-status").className = "healthy";

    } catch (error) {
        byId("connection-status").textContent =
            "● Database unavailable";

        byId("connection-status").className = "flagged";

        showError(error);
        return;
    }

    const tasks = [
        fetchJSON("/api/summary").then(renderSummary),

        fetchJSON("/api/magnets").then(async magnets => {
            const select = byId("magnet-select");

            magnets.forEach(magnet => {
                const option = document.createElement("option");

                option.value = magnet.magnet_id;
                option.textContent = magnet.magnet_id;

                select.appendChild(option);
            });

            if (magnets.length) {
                select.disabled = false;
                await loadMagnet(select.value);
            }
        }),

        fetchJSON("/api/anomalies").then(renderAnomalies),

        fetchJSON("/api/comparison").then(renderComparison)
    ];

    const results = await Promise.allSettled(tasks);

    results.forEach(result => {
        if (result.status === "rejected") {
            showError(result.reason);
        }
    });
}


byId("magnet-select").addEventListener(
    "change",
    event => loadMagnet(event.target.value)
);

initialiseDashboard();
