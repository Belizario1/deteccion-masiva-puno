const canvas = document.getElementById('simulationCanvas');
const ctx = canvas.getContext('2d');
const gridOverlay = document.getElementById('gridOverlay');
const crowdSlider = document.getElementById('crowdSlider');
const alertBanner = document.getElementById('alertBanner');
const logContainer = document.getElementById('logContainer');

// ═══════════════════════════════════════════
// CONFIG
// ═══════════════════════════════════════════
const GRID_COLS = 4;
const GRID_ROWS = 4;
let showHeatmap = false;
let people = [];
let paused = false;
let simTime = 0;
let frameCount = 0;
let fpsTimer = 0;
let lastFPS = 0;
let lastStatus = '';

// Canvas size = parent size
function resizeCanvas() {
    const feed = document.getElementById('videoFeed');
    canvas.width  = feed.clientWidth  || 640;
    canvas.height = feed.clientHeight || 480;
}
resizeCanvas();
window.addEventListener('resize', () => { resizeCanvas(); initGrid(); });

// ═══════════════════════════════════════════
// PERSON CLASS
// ═══════════════════════════════════════════
class Person {
    constructor() { this.reset(); }

    reset() {
        this.x  = Math.random() * canvas.width;
        this.y  = Math.random() * canvas.height;
        this.vx = (Math.random() - 0.5) * 2;
        this.vy = (Math.random() - 0.5) * 2;
        this.radius = 3 + Math.random() * 2;
        this.hue = 170 + Math.random() * 40;
    }

    update(speedMult) {
        this.x += this.vx * speedMult;
        this.y += this.vy * speedMult;
        if (this.x < 0 || this.x > canvas.width)  this.vx *= -1;
        if (this.y < 0 || this.y > canvas.height)  this.vy *= -1;
    }

    draw() {
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
        ctx.fillStyle = `hsl(${this.hue},80%,60%)`;
        ctx.shadowBlur = 4;
        ctx.shadowColor = `hsl(${this.hue},80%,60%)`;
        ctx.fill();
        ctx.shadowBlur = 0;
        // bounding box
        ctx.strokeStyle = `hsla(${this.hue},80%,60%,0.25)`;
        ctx.lineWidth = 1;
        ctx.strokeRect(this.x - 10, this.y - 20, 20, 40);
    }
}

// ═══════════════════════════════════════════
// GRID
// ═══════════════════════════════════════════
function initGrid() {
    gridOverlay.innerHTML = '';
    for (let i = 0; i < GRID_COLS * GRID_ROWS; i++) {
        const cell = document.createElement('div');
        cell.className = 'grid-cell';
        cell.id = `cell-${i}`;
        gridOverlay.appendChild(cell);
    }
}

// ═══════════════════════════════════════════
// SIMULATION UPDATE
// ═══════════════════════════════════════════
function updateSimulation(speedMult) {
    const targetCount = parseInt(crowdSlider.value);

    while (people.length < targetCount) people.push(new Person());
    while (people.length > targetCount) people.pop();

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const cellW = canvas.width  / GRID_COLS;
    const cellH = canvas.height / GRID_ROWS;
    const cellCounts = new Array(GRID_COLS * GRID_ROWS).fill(0);

    people.forEach(p => {
        p.update(speedMult);
        p.draw();
        const col = Math.min(GRID_COLS - 1, Math.floor(p.x / cellW));
        const row = Math.min(GRID_ROWS - 1, Math.floor(p.y / cellH));
        cellCounts[row * GRID_COLS + col]++;
    });

    updateGridVisuals(cellCounts, cellW, cellH);
}

// ═══════════════════════════════════════════
// GRID VISUALS
// ═══════════════════════════════════════════
function updateGridVisuals(counts, cellW, cellH) {
    let maxCount = 0, maxIndex = -1, totalDensity = 0;

    counts.forEach((count, i) => {
        const density = count / 5;
        totalDensity += density;
        if (count > maxCount) { maxCount = count; maxIndex = i; }

        const cell = document.getElementById(`cell-${i}`);
        const level = getDensityLevel(density);
        const col = levelColor(level);

        if (showHeatmap) {
            const alpha = Math.min(count / 10, 0.55);
            cell.style.backgroundColor = `rgba(${hexToRgb(col)},${alpha})`;
        } else {
            cell.style.backgroundColor = 'transparent';
        }

        cell.style.color = col;
        cell.innerHTML = count > 0
            ? `<span>P: ${count}</span><span>D: ${density.toFixed(1)}</span>`
            : '';
    });

    const avgDensity = (totalDensity / (GRID_COLS * GRID_ROWS)).toFixed(2);
    const status = getStatusLabel(avgDensity);
    const hotZone = maxIndex !== -1 ? `Zona ${maxIndex + 1}` : 'Ninguna';

    // update DOM stats
    document.getElementById('countValue').textContent  = people.length;
    document.getElementById('densityValue').textContent = avgDensity;
    document.getElementById('hotZoneValue').textContent = hotZone;

    // meters bar
    setMeter('personas', people.length, people.length / 100, 'var(--teal)');
    const col = statusColor(status);
    setMeter('densidad', avgDensity, avgDensity / 8, col);
    setMeter('zona', hotZone, maxCount / 15, status === 'NORMAL' ? 'var(--green)' : col);

    updateAlertBanner(status, avgDensity);
}

function setMeter(id, val, pct, col) {
    const ve = document.getElementById('mv-' + id);
    const be = document.getElementById('mb-' + id);
    if (ve) { ve.textContent = val; ve.style.color = col; }
    if (be) { be.style.width = Math.min(100, pct * 100).toFixed(1) + '%'; be.style.background = col; }
}

// ═══════════════════════════════════════════
// ALERT
// ═══════════════════════════════════════════
function getDensityLevel(d) {
    if (d < 2) return 'normal';
    if (d < 4) return 'precaucion';
    if (d < 6) return 'peligro';
    return 'emergencia';
}

function getStatusLabel(d) {
    if (d < 2) return 'NORMAL';
    if (d < 4) return 'PRECAUCIÓN';
    if (d < 6) return 'PELIGRO';
    return 'EMERGENCIA';
}

function statusColor(s) {
    return s === 'NORMAL' ? 'var(--green)'
         : s === 'PRECAUCIÓN' ? 'var(--gold)'
         : s === 'PELIGRO' ? '#ff8c00'
         : 'var(--red)';
}

function levelColor(l) {
    return l === 'normal' ? '#00e676'
         : l === 'precaucion' ? '#ffb300'
         : l === 'peligro' ? '#ff8c00'
         : '#ff3d57';
}

function hexToRgb(cssVar) {
    // returns r,g,b string for known vars
    const map = {
        '#00e676': '0,230,118',
        '#ffb300': '255,179,0',
        '#ff8c00': '255,140,0',
        '#ff3d57': '255,61,87'
    };
    return map[cssVar] || '0,229,192';
}

function updateAlertBanner(status, density) {
    const labels = {
        'NORMAL':    '● ESTADO: NORMAL',
        'PRECAUCIÓN':'⚠ PRECAUCIÓN',
        'PELIGRO':   '⛔ PELIGRO',
        'EMERGENCIA':'🚨 EMERGENCIA'
    };
    alertBanner.textContent = labels[status];

    const classMap = {
        'NORMAL': '', 'PRECAUCIÓN': 'precaucion',
        'PELIGRO': 'peligro', 'EMERGENCIA': 'emergencia'
    };
    alertBanner.className = 'alert-banner ' + (classMap[status] || '');

    if (status !== lastStatus) {
        const type = status === 'NORMAL' ? 'ok'
                   : status === 'EMERGENCIA' ? 'crit' : 'warn';
        addLog(`${labels[status]} — Densidad: ${density} p/m²`, type);
        lastStatus = status;
    }

    if (parseFloat(density) > 4 && Math.random() > 0.97) {
        addLog(`ALERTA: Alta densidad detectada (${density} p/m²)`, 'warn');
    }
}

// ═══════════════════════════════════════════
// ANIMATION LOOP
// ═══════════════════════════════════════════
let last = 0;
function animate(ts) {
    if (!paused) {
        const dt = Math.min((ts - last) / 1000, 0.05);
        last = ts;
        simTime += dt;
        frameCount++;

        if (ts - fpsTimer > 1000) {
            lastFPS = frameCount;
            frameCount = 0;
            fpsTimer = ts;
            document.getElementById('badge-fps').textContent = 'FPS: ' + lastFPS;
        }

        document.getElementById('badge-time').textContent = 'T = ' + simTime.toFixed(0) + ' s';
        updateSimulation(1);
    }
    requestAnimationFrame(animate);
}

// ═══════════════════════════════════════════
// CONTROLS
// ═══════════════════════════════════════════
function updateSlider(el, id, fmt) {
    const v = parseFloat(el.value);
    const mn = parseFloat(el.min), mx = parseFloat(el.max);
    el.style.background = `linear-gradient(to right, var(--teal) 0%, var(--teal) ${(v-mn)/(mx-mn)*100}%, #0a1d30 ${(v-mn)/(mx-mn)*100}%, #0a1d30 100%)`;
    const sv = document.getElementById('sv-' + id);
    if (sv) sv.textContent = fmt(v);
}

// Init slider track
crowdSlider.addEventListener('input', function() {
    updateSlider(this, 'crowd', v => v + '%');
});
updateSlider(crowdSlider, 'crowd', v => v + '%');

document.getElementById('toggleHeatmap').addEventListener('click', () => {
    showHeatmap = !showHeatmap;
    addLog('Mapa de calor ' + (showHeatmap ? 'activado' : 'desactivado'), 'info');
});

document.getElementById('resetSim').addEventListener('click', () => {
    people = [];
    simTime = 0;
    lastStatus = '';
    crowdSlider.value = 20;
    updateSlider(crowdSlider, 'crowd', v => v + '%');
    addLog('Simulación reiniciada', 'ok');
});

function loadScenario(name) {
    const s = {
        normal:     { crowd: 20 },
        candelaria: { crowd: 75 },
        emergencia: { crowd: 100 }
    };
    crowdSlider.value = s[name].crowd;
    updateSlider(crowdSlider, 'crowd', v => v + '%');
    people = [];
    lastStatus = '';
    addLog('Escenario "' + name.toUpperCase() + '" cargado', 'info');
}

// ═══════════════════════════════════════════
// LOG
// ═══════════════════════════════════════════
function addLog(message, type = 'info') {
    const entry = document.createElement('p');
    const time = new Date().toLocaleTimeString('es-PE');
    entry.textContent = `[${time}] ${message}`;
    entry.className = 'log-' + type;
    logContainer.prepend(entry);
    if (logContainer.children.length > 30) logContainer.removeChild(logContainer.lastChild);
}

// ═══════════════════════════════════════════
// INIT
// ═══════════════════════════════════════════
initGrid();
requestAnimationFrame(ts => { last = ts; fpsTimer = ts; animate(ts); });
addLog('Sistema de monitoreo activo — UNA Puno 2026', 'ok');
addLog('Modelo: HOG-OpenCV | Cuadrícula: 4×4', 'info');
addLog('Umbral de alerta: 4.0 personas/m²', 'info');
