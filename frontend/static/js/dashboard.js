// Dashboard JavaScript
const API_BASE = '';

// Chart instances
let cpuChart = null;
let predictionChart = null;
let coresChart = null;
let memoryChart = null;

// Initialize charts
function initCharts() {
    try {
        // CPU Usage Chart
        const cpuCanvas = document.getElementById('cpuChart');
        if (!cpuCanvas) {
            console.error('CPU chart canvas not found');
            return;
        }
        const cpuCtx = cpuCanvas.getContext('2d');
        cpuChart = new Chart(cpuCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'CPU Usage (%)',
                data: [],
                borderColor: 'rgb(102, 126, 234)',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            }
        }
    });
    } catch (error) {
        console.error('Error initializing CPU chart:', error);
    }

    try {
        // Prediction Chart
        const predCanvas = document.getElementById('predictionChart');
        if (!predCanvas) {
            console.error('Prediction chart canvas not found');
            return;
        }
        const predCtx = predCanvas.getContext('2d');
        predictionChart = new Chart(predCtx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Predicted CPU (%)',
                data: [],
                borderColor: 'rgb(255, 99, 132)',
                backgroundColor: 'rgba(255, 99, 132, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                borderDash: [5, 5]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            }
        }
    });
    } catch (error) {
        console.error('Error initializing prediction chart:', error);
    }

    // Cores Chart
    try {
        const coresCtx = document.getElementById('coresChart');
        if (coresCtx) {
            coresChart = new Chart(coresCtx.getContext('2d'), {
            type: 'bar',
            data: {
                labels: [],
                datasets: []
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            }
        });
        }
    } catch (e) {
        console.warn('Could not initialize cores chart:', e);
    }

    // Memory Chart
    try {
        const memoryCtx = document.getElementById('memoryChart');
        if (memoryCtx) {
            memoryChart = new Chart(memoryCtx.getContext('2d'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Memory Usage (%)',
                    data: [],
                    borderColor: 'rgb(75, 192, 192)',
                    backgroundColor: 'rgba(75, 192, 192, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        display: true
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            }
        });
        }
    } catch (e) {
        console.warn('Could not initialize memory chart:', e);
    }
}

// Update last update timestamp
function updateLastUpdateTime() {
    const now = new Date();
    const timeString = now.toLocaleTimeString('en-US', { 
        hour12: false, 
        hour: '2-digit', 
        minute: '2-digit', 
        second: '2-digit',
        fractionalSecondDigits: 3
    });
    const lastUpdateEl = document.getElementById('last-update');
    if (lastUpdateEl) {
        lastUpdateEl.textContent = `Last update: ${timeString}`;
    }
    
    // Pulse the status dot to indicate activity
    const statusDot = document.getElementById('status-dot');
    if (statusDot) {
        statusDot.style.animation = 'none';
        setTimeout(() => {
            statusDot.style.animation = 'pulse 2s infinite';
        }, 10);
    }
}

// Fetch and update current CPU
async function updateCurrentCPU() {
    try {
        const response = await fetch(`${API_BASE}/api/cpu/current`);
        if (response.ok) {
            const data = await response.json();
            const currentCpuEl = document.getElementById('current-cpu');
            const cpuCountEl = document.getElementById('cpu-count');
            
            if (currentCpuEl) currentCpuEl.textContent = data.cpu_percent.toFixed(1);
            if (cpuCountEl) cpuCountEl.textContent = data.cpu_count;
            
            // Update timestamp
            updateLastUpdateTime();
        }
    } catch (error) {
        console.error('Error fetching current CPU:', error);
    }
}

// Fetch and update CPU history chart
async function updateCPUHistory() {
    try {
        // Get last hour for more focused real-time view
        const response = await fetch(`${API_BASE}/api/cpu/history?hours=1`);
        if (response.ok) {
            const data = await response.json();
            
            if (!cpuChart) {
                console.error('CPU chart not initialized');
                return;
            }
            
            if (data && data.length > 0) {
                const labels = data.map(d => {
                    const date = new Date(d.timestamp);
                    // Show time with seconds for accuracy
                    return date.toLocaleTimeString('en-US', { 
                        hour12: false, 
                        hour: '2-digit', 
                        minute: '2-digit', 
                        second: '2-digit' 
                    });
                });
                const values = data.map(d => d.cpu_percent);
                
                // Keep only last 120 data points for performance (1 hour at 2-second intervals)
                const maxPoints = 120;
                const startIdx = Math.max(0, labels.length - maxPoints);
                
                cpuChart.data.labels = labels.slice(startIdx);
                cpuChart.data.datasets[0].data = values.slice(startIdx);
                cpuChart.update('none'); // Smooth animation
            }
        }
    } catch (error) {
        console.error('Error fetching CPU history:', error);
    }
}

// Fetch and update predictions
async function updatePredictions() {
    try {
        const response = await fetch(`${API_BASE}/api/cpu/predictions`);
        if (response.ok) {
            const data = await response.json();
            
            if (!predictionChart) {
                console.error('Prediction chart not initialized');
                return;
            }
            
            if (data && data.length > 0) {
                const labels = data.map(d => {
                    const date = new Date(d.timestamp);
                    return date.toLocaleTimeString();
                });
                const values = data.map(d => d.predicted_cpu);
                
                predictionChart.data.labels = labels;
                predictionChart.data.datasets[0].data = values;
                predictionChart.update('none');
                
                // Update predicted CPU stat
                const predictedElement = document.getElementById('predicted-cpu');
                if (predictedElement) {
                    predictedElement.textContent = data[data.length - 1].predicted_cpu.toFixed(1);
                }
            }
        }
    } catch (error) {
        console.error('Error fetching predictions:', error);
    }
}

// Fetch and update stats
async function updateStats() {
    try {
        const response = await fetch(`${API_BASE}/api/stats`);
        if (response.ok) {
            const data = await response.json();
            
            const updateElement = (id, value) => {
                const el = document.getElementById(id);
                if (el) el.textContent = value;
            };
            
            if (data.average !== undefined) updateElement('avg-cpu', data.average.toFixed(1));
            if (data.min !== undefined) updateElement('min-cpu', data.min.toFixed(1) + '%');
            if (data.max !== undefined) updateElement('max-cpu', data.max.toFixed(1) + '%');
            if (data.samples !== undefined) updateElement('samples', data.samples);
            if (data.active_alerts !== undefined) updateElement('active-alerts', data.active_alerts || 0);
            if (data.anomalies_24h !== undefined) updateElement('anomalies-count', data.anomalies_24h || 0);
            
            if (data.predicted !== undefined) {
                updateElement('predicted-cpu', data.predicted.toFixed(1));
            }
        } else {
            console.warn('Stats API returned non-OK status:', response.status);
        }
    } catch (error) {
        console.error('Error fetching stats:', error);
    }
}

// Fetch and update alerts
async function updateAlerts() {
    try {
        const response = await fetch(`${API_BASE}/api/alerts`);
        if (response.ok) {
            const data = await response.json();
            const alertsList = document.getElementById('alerts-list');
            
            if (data.length === 0) {
                alertsList.innerHTML = '<p class="no-alerts">No active alerts</p>';
            } else {
                alertsList.innerHTML = data.map(alert => {
                    const date = new Date(alert.timestamp);
                    const alertClass = alert.alert_type === 2 ? 'alert-critical' : 'alert-warning';
                    const alertType = alert.alert_type === 2 ? 'CRITICAL' : 'WARNING';
                    
                    return `
                        <div class="alert-item ${alertClass}">
                            <div class="alert-time">${date.toLocaleString()} - ${alertType}</div>
                            <div class="alert-message">${alert.message}</div>
                        </div>
                    `;
                }).join('');
            }
        }
    } catch (error) {
        console.error('Error fetching alerts:', error);
    }
}

// Make a new prediction (optimized with caching)
let lastPredictionTime = 0;
const PREDICTION_CACHE_MS = 5000; // Cache predictions for 5 seconds

async function makePrediction(force=false) {
    try {
        const now = Date.now();
        // Use cache if prediction was made recently
        if (!force && (now - lastPredictionTime) < PREDICTION_CACHE_MS) {
            return; // Skip if cached
        }
        
        const startTime = performance.now();
        const response = await fetch(`${API_BASE}/api/cpu/predict?horizon=30`);
        const fetchTime = performance.now() - startTime;
        
        if (response.ok) {
            const data = await response.json();
            lastPredictionTime = now;
            console.log(`Prediction made in ${fetchTime.toFixed(0)}ms:`, data);
            
            // Update predictions chart immediately
            updatePredictions();
            
            // Update predicted CPU stat card
            const predictedEl = document.getElementById('predicted-cpu');
            if (predictedEl && data.predicted_cpu !== undefined) {
                predictedEl.textContent = data.predicted_cpu.toFixed(1);
            }
        }
    } catch (error) {
        console.error('Error making prediction:', error);
    }
}

// Fetch and update anomalies
async function updateAnomalies() {
    try {
        const response = await fetch(`${API_BASE}/api/anomalies?limit=10`);
        if (response.ok) {
            const data = await response.json();
            const anomaliesList = document.getElementById('anomalies-list');
            
            if (!anomaliesList) {
                console.error('Anomalies list element not found');
                return;
            }
            
            if (data.length === 0) {
                anomaliesList.innerHTML = '<p class="no-anomalies">No anomalies detected</p>';
            } else {
                anomaliesList.innerHTML = data.map(anomaly => {
                    const date = new Date(anomaly.timestamp);
                    const severityClass = anomaly.severity >= 0.8 ? 'anomaly-high' : 
                                         anomaly.severity >= 0.5 ? 'anomaly-medium' : 'anomaly-low';
                    const typeLabel = anomaly.anomaly_type.replace('_', ' ').toUpperCase();
                    
                    let details = '';
                    if (anomaly.change_percent !== null && anomaly.change_percent !== undefined) {
                        details = `Change: ${anomaly.change_percent.toFixed(1)}%`;
                    } else if (anomaly.z_score !== null && anomaly.z_score !== undefined) {
                        details = `Z-score: ${anomaly.z_score.toFixed(2)}`;
                    }
                    
                    return `
                        <div class="anomaly-item ${severityClass}">
                            <div class="anomaly-header">
                                <span class="anomaly-type">${typeLabel}</span>
                                <span class="anomaly-time">${date.toLocaleString()}</span>
                            </div>
                            <div class="anomaly-message">${anomaly.message}</div>
                            <div class="anomaly-details">
                                CPU: ${anomaly.cpu_value.toFixed(1)}% | Severity: ${(anomaly.severity * 100).toFixed(0)}%${details ? ' | ' + details : ''}
                            </div>
                        </div>
                    `;
                }).join('');
            }
        }
    } catch (error) {
        console.error('Error fetching anomalies:', error);
    }
}

// Fetch and update high-load processes
async function updateHighLoadProcesses() {
    try {
        const response = await fetch(`${API_BASE}/api/processes/high-load`);
        if (response.ok) {
            const data = await response.json();
            const processesList = document.getElementById('high-load-processes');
            
            if (!processesList) {
                console.error('High-load processes list element not found');
                return;
            }
            
            if (data.length === 0) {
                processesList.innerHTML = '<p class="no-processes">No high-load processes detected</p>';
            } else {
                processesList.innerHTML = data.map(proc => {
                    const severityClass = proc.severity >= 70 ? 'process-critical' : 
                                         proc.severity >= 40 ? 'process-warning' : 'process-info';
                    
                    const remediesHtml = proc.remedies.map(remedy => {
                        const remedyTypeClass = remedy.type === 'critical' ? 'remedy-critical' :
                                               remedy.type === 'warning' ? 'remedy-warning' : 'remedy-info';
                        return `
                            <div class="remedy-item ${remedyTypeClass}">
                                <div class="remedy-header">
                                    <span class="remedy-type">${remedy.type.toUpperCase()}</span>
                                    <span class="remedy-title">${remedy.title}</span>
                                </div>
                                <div class="remedy-description">${remedy.description}</div>
                                <div class="remedy-actions">
                                    <strong>Recommended Actions:</strong>
                                    <ul>
                                        ${remedy.actions.map(action => `<li>${action}</li>`).join('')}
                                    </ul>
                                </div>
                            </div>
                        `;
                    }).join('');
                    
                    return `
                        <div class="process-item ${severityClass}">
                            <div class="process-header">
                                <div class="process-name-section">
                                    <span class="process-name">${proc.process_name}</span>
                                    <span class="process-instances">${proc.instance_count} instance(s)</span>
                                </div>
                                <div class="process-metrics">
                                    <span class="metric">Avg: ${proc.avg_cpu.toFixed(1)}%</span>
                                    <span class="metric">Max: ${proc.max_cpu.toFixed(1)}%</span>
                                    <span class="metric">Recent: ${proc.recent_cpu.toFixed(1)}%</span>
                                    <span class="severity-badge">Severity: ${proc.severity.toFixed(0)}/100</span>
                                </div>
                            </div>
                            <div class="process-details">
                                <div class="process-stats">
                                    <span>High CPU Ratio: ${(proc.high_cpu_ratio * 100).toFixed(1)}%</span>
                                    ${proc.avg_memory > 0 ? `<span>Avg Memory: ${proc.avg_memory.toFixed(1)}%</span>` : ''}
                                </div>
                                <div class="remedies-section">
                                    <h4>💡 Recommended Remedies:</h4>
                                    ${remediesHtml}
                                </div>
                            </div>
                        </div>
                    `;
                }).join('');
            }
        }
    } catch (error) {
        console.error('Error fetching high-load processes:', error);
    }
}

// Initialize dashboard
function init() {
    console.log('Initializing dashboard...');
    try {
        initCharts();
        console.log('Charts initialized');
    } catch (error) {
        console.error('Error initializing charts:', error);
    }
    
    // Load data immediately, then wait for charts
    // Initial data load (immediate for real-time feel)
    updateCurrentCPU();
    updateStats();
    updateCoreUtilization();
    updateMemory();
    
    // Wait a bit for charts to be ready, then load chart data
    setTimeout(() => {
        updateCPUHistory();
        updatePredictions();
        updateAlerts();
        updateAnomalies();
        updateHighLoadProcesses();
        updateTopThreads();
        updateGPU();
    }, 300); // Reduced wait time for faster initial load
    
    // Set up periodic updates (outside setTimeout so they start immediately)
    // Real-time updates for accurate monitoring
    setInterval(updateCurrentCPU, 1000); // Every 1 second for real-time accuracy
    setInterval(updateCPUHistory, 5000); // Every 5 seconds (reduced for smoother updates)
    setInterval(updatePredictions, 10000); // Every 10 seconds (faster updates)
    setInterval(updateStats, 2000); // Every 2 seconds for real-time stats
    setInterval(updateAlerts, 5000); // Every 5 seconds
    setInterval(updateAnomalies, 10000); // Every 10 seconds
    setInterval(updateHighLoadProcesses, 15000); // Every 15 seconds
    setInterval(() => makePrediction(), 15000); // Make prediction every 15 seconds (faster)
    setInterval(updateCoreUtilization, 2000); // Every 2 seconds for real-time core data
    setInterval(updateTopThreads, 10000); // Every 10 seconds
    setInterval(updateMemory, 2000); // Every 2 seconds for real-time memory
    setInterval(updateGPU, 5000); // Every 5 seconds
}

// Update per-core CPU utilization
async function updateCoreUtilization() {
    try {
        const response = await fetch(`${API_BASE}/api/cpu/cores`);
        if (response.ok) {
            const data = await response.json();
            
            if (!data || data.error) {
                console.warn('No core data available yet');
                return;
            }
            
            if (data.length > 0) {
                if (coresChart) {
                    const cores = data.map(d => `Core ${d.core}`);
                    const values = data.map(d => d.cpu_percent);
                    
                    coresChart.data.labels = cores;
                    coresChart.data.datasets = [{
                        label: 'CPU Usage (%)',
                        data: values,
                        backgroundColor: values.map(v => {
                            if (v > 80) return 'rgba(220, 53, 69, 0.8)';
                            if (v > 50) return 'rgba(255, 193, 7, 0.8)';
                            return 'rgba(102, 126, 234, 0.8)';
                        }),
                        borderColor: 'rgb(102, 126, 234)',
                        borderWidth: 1
                    }];
                    coresChart.update('none');
                }
                
                // Update core cards
                const coresGrid = document.getElementById('cores-grid');
                if (coresGrid) {
                    coresGrid.innerHTML = data.map(core => `
                        <div class="core-card">
                            <div class="core-label">Core ${core.core}</div>
                            <div class="core-value" style="color: ${core.cpu_percent > 80 ? '#dc3545' : core.cpu_percent > 50 ? '#ffc107' : '#667eea'}">
                                ${core.cpu_percent.toFixed(1)}%
                            </div>
                            <div class="core-bar">
                                <div class="core-bar-fill" style="width: ${core.cpu_percent}%; background: ${core.cpu_percent > 80 ? '#dc3545' : core.cpu_percent > 50 ? '#ffc107' : '#667eea'}"></div>
                            </div>
                        </div>
                    `).join('');
                }
            } else {
                const coresGrid = document.getElementById('cores-grid');
                if (coresGrid) {
                    coresGrid.innerHTML = '<p style="text-align: center; color: #999; padding: 20px;">No core data available yet. Data collection in progress...</p>';
                }
            }
        } else if (response.status === 404) {
            const coresGrid = document.getElementById('cores-grid');
            if (coresGrid) {
                coresGrid.innerHTML = '<p style="text-align: center; color: #999; padding: 20px;">No core data available yet. Data collection in progress...</p>';
            }
        }
    } catch (error) {
        console.error('Error fetching core utilization:', error);
    }
}

// Update top threads
async function updateTopThreads() {
    try {
        const response = await fetch(`${API_BASE}/api/threads/top?limit=20`);
        const threadsList = document.getElementById('top-threads');
        
        if (!threadsList) return;
        
        if (response.ok) {
            const data = await response.json();
            
            if (!data || data.error) {
                threadsList.innerHTML = '<p class="no-threads">No thread data available yet. Data collection in progress...</p>';
                return;
            }
            
            if (data.length === 0) {
                threadsList.innerHTML = '<p class="no-threads">No thread data available yet. Data collection in progress...</p>';
                return;
            }
            
            threadsList.innerHTML = data.map(thread => `
                <div class="thread-item">
                    <div class="thread-info">
                        <span class="thread-process">${thread.process_name}</span>
                        <span class="thread-id">TID: ${thread.thread_id}</span>
                        <span class="thread-pid">PID: ${thread.pid}</span>
                    </div>
                    <div class="thread-cpu">${thread.cpu_percent.toFixed(2)}%</div>
                </div>
            `).join('');
        } else if (response.status === 404) {
            threadsList.innerHTML = '<p class="no-threads">No thread data available yet. Data collection in progress...</p>';
        }
    } catch (error) {
        console.error('Error fetching top threads:', error);
        const threadsList = document.getElementById('top-threads');
        if (threadsList) {
            threadsList.innerHTML = '<p class="no-threads">Error loading thread data</p>';
        }
    }
}

// Update memory usage
async function updateMemory() {
    try {
        const response = await fetch(`${API_BASE}/api/memory/current`);
        if (response.ok) {
            const data = await response.json();
            
            if (!data || data.error) {
                console.warn('No memory data available yet');
                return;
            }
            
            // Format bytes to human readable
            const formatBytes = (bytes) => {
                if (!bytes || bytes === 0) return '0 B';
                const k = 1024;
                const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
                const i = Math.floor(Math.log(bytes) / Math.log(k));
                return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
            };
            
            if (document.getElementById('memory-used')) {
                document.getElementById('memory-used').textContent = formatBytes(data.used);
            }
            if (document.getElementById('memory-available')) {
                document.getElementById('memory-available').textContent = formatBytes(data.available);
            }
            if (document.getElementById('memory-total')) {
                document.getElementById('memory-total').textContent = formatBytes(data.total);
            }
            if (document.getElementById('memory-percent')) {
                document.getElementById('memory-percent').textContent = data.percent.toFixed(1) + '%';
            }
            
            // Update memory chart
            const historyResponse = await fetch(`${API_BASE}/api/memory/history?hours=1`);
            if (historyResponse.ok && memoryChart) {
                const historyData = await historyResponse.json();
                if (historyData && historyData.length > 0) {
                    const labels = historyData.map(d => {
                        const date = new Date(d.timestamp);
                        return date.toLocaleTimeString();
                    });
                    const values = historyData.map(d => d.percent);
                    
                    memoryChart.data.labels = labels;
                    memoryChart.data.datasets[0].data = values;
                    memoryChart.update('none');
                }
            }
        } else if (response.status === 404) {
            console.warn('Memory data not available yet');
        }
    } catch (error) {
        console.error('Error fetching memory data:', error);
    }
}

// Update GPU usage
async function updateGPU() {
    try {
        // First get list of GPUs
        const listResponse = await fetch(`${API_BASE}/api/gpu/list`);
        if (!listResponse.ok) {
            return;
        }
        
        const gpus = await listResponse.json();
        const gpuContainer = document.getElementById('gpu-container');
        
        if (!gpuContainer || gpus.length === 0) {
            if (gpuContainer) {
                gpuContainer.innerHTML = '<p class="no-gpu">No GPU detected or GPU monitoring not available</p>';
            }
            return;
        }
        
        // Fetch data for each GPU
        const gpuDataPromises = gpus.map(gpu => 
            fetch(`${API_BASE}/api/gpu/current?gpu_id=${gpu.gpu_id}`).then(r => r.json())
        );
        
        const gpuDataArray = await Promise.all(gpuDataPromises);
        
        gpuContainer.innerHTML = gpuDataArray.map((gpu, idx) => `
            <div class="gpu-card">
                <h4>${gpu.gpu_name || `GPU ${gpu.gpu_id}`}</h4>
                <div class="gpu-stats">
                    <div class="gpu-stat">
                        <span class="gpu-label">Utilization:</span>
                        <span class="gpu-value">${gpu.utilization_percent ? gpu.utilization_percent.toFixed(1) + '%' : 'N/A'}</span>
                    </div>
                    <div class="gpu-stat">
                        <span class="gpu-label">Memory:</span>
                        <span class="gpu-value">${gpu.memory_used && gpu.memory_total ? 
                            `${gpu.memory_used.toFixed(0)} MB / ${gpu.memory_total.toFixed(0)} MB (${gpu.memory_percent.toFixed(1)}%)` : 
                            'N/A'}</span>
                    </div>
                    ${gpu.temperature ? `
                    <div class="gpu-stat">
                        <span class="gpu-label">Temperature:</span>
                        <span class="gpu-value">${gpu.temperature.toFixed(1)}°C</span>
                    </div>
                    ` : ''}
                    ${gpu.power_draw ? `
                    <div class="gpu-stat">
                        <span class="gpu-label">Power:</span>
                        <span class="gpu-value">${gpu.power_draw.toFixed(1)}W</span>
                    </div>
                    ` : ''}
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error fetching GPU data:', error);
    }
}

// Start when page loads
document.addEventListener('DOMContentLoaded', init);

