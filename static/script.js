// Global variables
let isConnected = false;
let dataUpdateInterval;

// Load available ports on page load
window.addEventListener('DOMContentLoaded', () => {
    loadPorts();
    
    // Setup event listeners
    document.getElementById('connectBtn').addEventListener('click', connectDevice);
    document.getElementById('disconnectBtn').addEventListener('click', disconnectDevice);
    document.getElementById('refreshBtn').addEventListener('click', loadPorts);
    
    // Start polling for GPS data every 1 second
    dataUpdateInterval = setInterval(updateGPSData, 1000);
});

// Load available ports
function loadPorts() {
    showStatus('Loading ports...', 'info');
    
    fetch('/api/ports')
        .then(response => response.json())
        .then(data => {
            const portSelect = document.getElementById('portSelect');
            portSelect.innerHTML = '';
            
            if (data.ports.length === 0) {
                portSelect.innerHTML = '<option value="">No ports found</option>';
                showStatus('No serial ports found. Check your USB connection.', 'error');
            } else {
                data.ports.forEach(port => {
                    const option = document.createElement('option');
                    option.value = port;
                    option.textContent = port;
                    portSelect.appendChild(option);
                });
                
                if (data.ports.length === 1) {
                    portSelect.value = data.ports[0];
                    showStatus(`Found ${data.ports.length} port: ${data.ports[0]}`, 'success');
                } else {
                    showStatus(`Found ${data.ports.length} ports. Select one to connect.`, 'info');
                }
            }
        })
        .catch(error => {
            console.error('Error loading ports:', error);
            showStatus('Error loading ports: ' + error, 'error');
        });
}

// Connect to device
function connectDevice() {
    const portSelect = document.getElementById('portSelect');
    const port = portSelect.value;
    
    if (!port) {
        showStatus('Please select a serial port', 'error');
        return;
    }
    
    const connectBtn = document.getElementById('connectBtn');
    connectBtn.disabled = true;
    connectBtn.innerHTML = '<span class="spinner"></span> Connecting...';
    
    fetch('/api/connect', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ port: port })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            isConnected = true;
            showStatus(`✓ Connected to ${port}`, 'success');
            document.getElementById('connectBtn').disabled = true;
            document.getElementById('disconnectBtn').disabled = false;
            portSelect.disabled = true;
            document.getElementById('refreshBtn').disabled = true;
            updateStatus('connected');
        } else {
            throw new Error(data.error);
        }
    })
    .catch(error => {
        console.error('Connection error:', error);
        showStatus('Connection failed: ' + error.message, 'error');
        connectBtn.disabled = false;
        connectBtn.innerHTML = '🔌 Connect';
        updateStatus('error');
    });
}

// Disconnect from device
function disconnectDevice() {
    const disconnectBtn = document.getElementById('disconnectBtn');
    disconnectBtn.disabled = true;
    disconnectBtn.innerHTML = '<span class="spinner"></span> Disconnecting...';
    
    fetch('/api/disconnect', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            isConnected = false;
            showStatus('✓ Disconnected', 'success');
            document.getElementById('connectBtn').disabled = false;
            document.getElementById('disconnectBtn').disabled = true;
            document.getElementById('portSelect').disabled = false;
            document.getElementById('refreshBtn').disabled = false;
            updateStatus('disconnected');
            disconnectBtn.innerHTML = '❌ Disconnect';
        }
    })
    .catch(error => {
        console.error('Disconnection error:', error);
        showStatus('Disconnection failed: ' + error.message, 'error');
        disconnectBtn.disabled = false;
        disconnectBtn.innerHTML = '❌ Disconnect';
    });
}

// Update GPS data from server
function updateGPSData() {
    fetch('/api/data')
        .then(response => response.json())
        .then(data => {
            // Update status
            updateStatus(data.status);
            
            // Position Data
            document.getElementById('lat').textContent = data.latitude ? data.latitude.toFixed(6) + '°' : '--';
            document.getElementById('lat_dir').textContent = data.lat_dir || '--';
            document.getElementById('lon').textContent = data.longitude ? data.longitude.toFixed(6) + '°' : '--';
            document.getElementById('lon_dir').textContent = data.lon_dir || '--';
            document.getElementById('alt').textContent = data.altitude ? data.altitude.toFixed(1) + ' m' : '--';
            document.getElementById('geoisep').textContent = data.geoid_separation ? data.geoid_separation.toFixed(1) + ' m' : '--';
            
            // Time Data
            document.getElementById('time').textContent = data.timestamp || '--';
            document.getElementById('date').textContent = data.date || '--';
            document.getElementById('lastupdate').textContent = data.last_update ? new Date(data.last_update).toLocaleTimeString() : '--';
            document.getElementById('agegps').textContent = data.age_gps_data ? data.age_gps_data.toFixed(1) + ' s' : '--';
            
            // Velocity Data
            document.getElementById('speedkt').textContent = data.speed !== null ? data.speed.toFixed(2) + ' kt' : '--';
            document.getElementById('speedkmh').textContent = data.speed_kmh !== null ? data.speed_kmh.toFixed(2) + ' km/h' : '--';
            document.getElementById('coursetrue').textContent = data.course_true ? data.course_true.toFixed(1) + '°' : '--';
            document.getElementById('coursemag').textContent = data.course_magnetic ? data.course_magnetic.toFixed(1) + '°' : '--';
            document.getElementById('magvar').textContent = data.magnetic_variation ? data.magnetic_variation.toFixed(1) + '°' : '--';
            
            // Signal Quality
            document.getElementById('fixqual').textContent = getFixQualityText(data.fix_quality, true);
            document.getElementById('fixtype').textContent = getFixTypeText(data.fix_type);
            document.getElementById('satellites').textContent = data.satellites || '0';
            document.getElementById('satinview').textContent = data.satellites_in_view || '0';
            document.getElementById('hdop').textContent = data.hdop ? data.hdop.toFixed(2) : '--';
            document.getElementById('vdop').textContent = data.vdop ? data.vdop.toFixed(2) : '--';
            document.getElementById('pdop').textContent = data.pdop ? data.pdop.toFixed(2) : '--';
            document.getElementById('laterr').textContent = data.lat_error ? data.lat_error.toFixed(2) + ' m' : '--';
            document.getElementById('lonerr').textContent = data.lon_error ? data.lon_error.toFixed(2) + ' m' : '--';
            document.getElementById('alterr').textContent = data.alt_error ? data.alt_error.toFixed(2) + ' m' : '--';
            
            // Fix Information
            document.getElementById('statusmsg').textContent = data.status_msg || '--';
            document.getElementById('selmode').textContent = data.selection_mode === 'A' ? 'Automatic' : (data.selection_mode === 'M' ? 'Manual' : '--');
            document.getElementById('modeindicator').textContent = getModeIndicatorText(data.mode_indicator);
            document.getElementById('refstationid').textContent = data.ref_station_id || '--';
            
            // Satellite Data
            if (data.satellite_ids && data.satellite_ids.length > 0) {
                document.getElementById('satids').textContent = data.satellite_ids.join(', ');
                displaySatelliteTable(data.satellite_details);
            } else {
                document.getElementById('satids').textContent = '--';
                document.getElementById('satelliteTable').innerHTML = '';
            }
            
            // Update error if present
            if (data.error) {
                showStatus('Error: ' + data.error, 'error');
            }
        })
        .catch(error => {
            console.error('Error updating GPS data:', error);
        });
}

// Update status display
function updateStatus(status) {
    const statusElement = document.getElementById('status');
    
    if (status === 'connected') {
        statusElement.textContent = 'Connected';
        statusElement.className = 'badge badge-connected';
    } else if (status === 'error') {
        statusElement.textContent = 'Error';
        statusElement.className = 'badge badge-error';
    } else {
        statusElement.textContent = 'Disconnected';
        statusElement.className = 'badge badge-disconnected';
    }
}

// Show status message
function showStatus(message, type) {
    const statusMsg = document.getElementById('statusMsg');
    statusMsg.textContent = message;
    statusMsg.className = `status-message show ${type}`;
}

// Get fix quality text
function getFixQualityText(quality, includeIcon = false) {
    const qualityMap = {
        0: 'Invalid',
        1: 'GPS Fix',
        2: 'DGPS Fix',
        3: 'PPS Fix',
        4: 'RTK',
        5: 'Float RTK',
        6: 'Estimated',
        7: 'Manual',
        8: 'Simulation'
    };
    const text = qualityMap[quality] || '--';
    if (includeIcon) {
        return (quality > 0 ? '✓ ' : '❌ ') + text;
    }
    return text;
}

// Get fix type text
function getFixTypeText(fixType) {
    const fixMap = {
        1: 'No Fix',
        2: '2D Fix',
        3: '3D Fix'
    };
    return fixMap[fixType] || '--';
}

// Get mode indicator text
function getModeIndicatorText(mode) {
    const modeMap = {
        'A': 'Autonomous',
        'D': 'DGPS',
        'E': 'Dead Reckoning',
        'N': 'Not Valid'
    };
    return modeMap[mode] || '--';
}

// Display satellite details table
function displaySatelliteTable(satelliteDetails) {
    if (!satelliteDetails || satelliteDetails.length === 0) {
        document.getElementById('satelliteTable').innerHTML = '';
        return;
    }

    let html = '<table style="width: 100%; border-collapse: collapse; font-size: 0.9em;">';
    html += '<tr style="background: #f0f0f0; border-bottom: 2px solid #667eea;">';
    html += '<th style="padding: 8px; text-align: left;">Sat ID</th>';
    html += '<th style="padding: 8px; text-align: left;">Elevation</th>';
    html += '<th style="padding: 8px; text-align: left;">Azimuth</th>';
    html += '<th style="padding: 8px; text-align: left;">SNR</th>';
    html += '</tr>';

    satelliteDetails.forEach(sat => {
        if (sat.id) {
            const elev = sat.elevation ? sat.elevation.toFixed(0) + '°' : '--';
            const azim = sat.azimuth ? sat.azimuth.toFixed(0) + '°' : '--';
            const snr = sat.snr ? sat.snr.toFixed(0) + ' dB' : '--';
            
            html += `<tr style="border-bottom: 1px solid #e0e0e0;">`;
            html += `<td style="padding: 8px;">${sat.id}</td>`;
            html += `<td style="padding: 8px;">${elev}</td>`;
            html += `<td style="padding: 8px;">${azim}</td>`;
            html += `<td style="padding: 8px;">${snr}</td>`;
            html += `</tr>`;
        }
    });

    html += '</table>';
    document.getElementById('satelliteTable').innerHTML = html;
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (isConnected) {
        fetch('/api/disconnect', { method: 'POST' });
    }
    clearInterval(dataUpdateInterval);
});
