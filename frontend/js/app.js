/**
 * Tibet Anomaly Monitoring System - Frontend Application
 */

class AnomalyMonitor {
    constructor() {
        this.isProcessing = false;
        this.confidenceThreshold = 0.5;
        this.backendHttpBase = this.resolveBackendHttpBase();
        this.backendWsBase = this.resolveBackendWsBase();
        this.stats = {
            total: 0,
            anomalies: 0,
            people: 0,
            fps: 0,
        };
        this.lastFrameTime = 0;
        this.animationId = null;
        this.ws = null;

        this.initElements();
        this.initEventListeners();
        this.updateTime();
        setInterval(() => this.updateTime(), 1000);
    }

    resolveBackendHttpBase() {
        if (window.location.port === '8001') {
            return window.location.origin;
        }
        return `${window.location.protocol}//${window.location.hostname}:8001`;
    }

    resolveBackendWsBase() {
        const wsProtocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
        if (window.location.port === '8001') {
            return `${wsProtocol}://${window.location.host}`;
        }
        return `${wsProtocol}://${window.location.hostname}:8001`;
    }

    initElements() {
        this.video = document.getElementById('video-stream');
        this.canvas = document.getElementById('detection-canvas');
        this.ctx = this.canvas.getContext('2d');

        this.btnStart = document.getElementById('btn-start');
        this.btnStop = document.getElementById('btn-stop');
        this.btnScreenshot = document.getElementById('btn-screenshot');
        this.btnLoadVideo = document.getElementById('btn-load-video');
        this.btnLoadPath = document.getElementById('btn-load-path');

        this.videoSource = document.getElementById('video-source');
        this.streamUrl = document.getElementById('stream-url');
        this.videoFile = document.getElementById('video-file');
        this.videoPath = document.getElementById('video-path');
        this.confidenceSlider = document.getElementById('confidence-threshold');
        this.thresholdValue = document.getElementById('threshold-value');

        this.resultsList = document.getElementById('detection-results');
        this.alertsList = document.getElementById('alerts-list');
        this.streamStatus = document.getElementById('stream-status');

        this.statTotal = document.getElementById('stat-total');
        this.statAnomalies = document.getElementById('stat-anomalies');
        this.statPeople = document.getElementById('stat-people');
        this.statFps = document.getElementById('stat-fps');

        this.systemStatus = document.getElementById('system-status');
    }

    initEventListeners() {
        this.btnStart.addEventListener('click', () => this.startDetection());
        this.btnStop.addEventListener('click', () => this.stopDetection());
        this.btnScreenshot.addEventListener('click', () => this.takeScreenshot());
        
        this.btnLoadVideo?.addEventListener('click', () => this.videoFile.click());
        this.btnLoadPath?.addEventListener('click', () => this.loadVideoByPath());

        this.videoFile?.addEventListener('change', (e) => this.loadVideoFile(e));

        this.videoSource.addEventListener('change', (e) => this.handleSourceChange(e));
        this.confidenceSlider.addEventListener('input', (e) => {
            this.confidenceThreshold = e.target.value / 100;
            this.thresholdValue.textContent = `${e.target.value}%`;
        });

        this.video.addEventListener('loadedmetadata', () => {
            this.canvas.width = this.video.videoWidth;
            this.canvas.height = this.video.videoHeight;
            this.setStreamStatus(`视频已加载: ${this.video.videoWidth}x${this.video.videoHeight}`);
        });
        
        this.video.addEventListener('ended', () => {
            this.setStreamStatus('视频播放完成');
            this.stopDetection();
        });
    }

    setStreamStatus(message) {
        this.streamStatus.textContent = message;
    }

    loadVideoFile(e) {
        const file = e.target.files[0];
        if (!file) return;

        this.video.src = URL.createObjectURL(file);
        this.setStreamStatus(`视频已加载: ${file.name}`);
        this.video.play().catch(() => {
            this.setStreamStatus(`视频已加载，点击播放: ${file.name}`);
        });
    }

    loadVideoByPath() {
        const path = this.videoPath.value.trim();
        if (!path) {
            alert('请输入视频路径');
            return;
        }
        
        const normalizedPath = path.replace(/^data\//, '');
        const videoUrl = `${this.backendHttpBase}/video/${normalizedPath}`;
        this.video.src = videoUrl;
        this.video.onloadeddata = () => {
            this.setStreamStatus(`视频已加载: ${path}`);
            this.video.play().catch(() => {
                this.setStreamStatus(`视频已加载，点击播放: ${path}`);
            });
        };
        this.video.onerror = () => {
            this.setStreamStatus('视频加载失败');
            alert('视频加载失败，请检查路径');
        };
    }

    handleSourceChange(e) {
        const source = e.target.value;
        const streamGroup = document.querySelector('.stream-url-group');
        const pathGroup = document.getElementById('video-path-group');

        if (streamGroup) {
            streamGroup.style.display = source === 'stream' ? 'flex' : 'none';
        }

        if (pathGroup) {
            pathGroup.style.display = source === 'file' ? 'flex' : 'none';
        }

        if (source === 'camera') {
            this.initCamera();
        }
    }

    async initCamera() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                video: { width: 1280, height: 720 }
            });
            this.video.srcObject = stream;
            this.setStreamStatus('摄像头已连接');
        } catch (err) {
            console.error('Camera error:', err);
            this.setStreamStatus('摄像头访问失败');
        }
    }

    async startDetection() {
        const source = this.videoSource.value;

        try {
            if (source === 'camera') {
                await this.initCamera();
                this.startFrameProcessing();
            } else if (source === 'file') {
                // Check if video is already loaded
                if (!this.video.src || this.video.readyState < 2) {
                    // Try to load by path first
                    const path = this.videoPath.value.trim();
                    if (path) {
                        await this.loadVideoByPath();
                    } else {
                        alert('请先加载视频文件');
                        return;
                    }
                }
                this.video.play();
                this.startFrameProcessing();
            } else if (source === 'stream') {
                const url = this.streamUrl.value;
                if (!url) {
                    alert('请输入视频流地址');
                    return;
                }
                this.connectWebSocket(url);
                this.setStreamStatus('正在连接视频流...');
            }

            this.btnStart.disabled = true;
            this.btnStop.disabled = false;
            this.isProcessing = true;
            this.systemStatus.textContent = '检测中';
            this.systemStatus.className = 'status warning';

        } catch (err) {
            console.error('Start detection error:', err);
            alert('启动检测失败: ' + err.message);
        }
    }

    stopDetection() {
        this.isProcessing = false;

        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
            this.animationId = null;
        }

        if (this.video.srcObject) {
            this.video.srcObject.getTracks().forEach(track => track.stop());
        }

        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }

        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        this.btnStart.disabled = false;
        this.btnStop.disabled = true;
        this.setStreamStatus('检测已停止');
        this.systemStatus.textContent = '系统正常';
        this.systemStatus.className = 'status normal';
    }

    startFrameProcessing() {
        const processFrame = async () => {
            if (!this.isProcessing) return;

            const now = performance.now();
            const delta = now - this.lastFrameTime;

            if (delta > 100) {
                this.stats.fps = Math.round(1000 / delta);
                this.lastFrameTime = now;

                try {
                    await this.detectFrame();
                } catch (err) {
                    console.error('Detection error:', err);
                }
            }

            this.animationId = requestAnimationFrame(processFrame);
        };

        processFrame();
    }

    async detectFrame() {
        if (this.video.readyState !== 4) return;

        const tempCanvas = document.createElement('canvas');
        tempCanvas.width = this.video.videoWidth;
        tempCanvas.height = this.video.videoHeight;
        const tempCtx = tempCanvas.getContext('2d');
        tempCtx.drawImage(this.video, 0, 0);

        const imageData = tempCanvas.toDataURL('image/jpeg', 0.8);

        try {
            const response = await fetch(`${this.backendHttpBase}/api/detect/base64`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ image_data: imageData.split(',')[1] }),
            });

            if (!response.ok) throw new Error('Detection failed');

            const data = await response.json();
            this.handleDetectionResults(data);
        } catch (err) {
            console.error('API error:', err);
        }
    }

    handleDetectionResults(data) {
        if (!data.success) return;

        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        const detections = data.detections || [];
        this.stats.total += detections.length;
        this.stats.anomalies = detections.filter(d => d.is_anomaly).length;
        this.stats.people = detections.filter(d => d.class_name === 'person').length;

        this.updateStats();
        this.drawDetections(detections, data.image_width, data.image_height);
        this.updateResultsList(detections);

        if (this.stats.anomalies > 0) {
            this.addAlert(this.stats.anomalies);
        }
    }

    drawDetections(detections, imgWidth, imgHeight) {
        const scaleX = this.canvas.width / imgWidth;
        const scaleY = this.canvas.height / imgHeight;

        detections.forEach(det => {
            const x1 = det.x1 * scaleX;
            const y1 = det.y1 * scaleY;
            const x2 = det.x2 * scaleX;
            const y2 = det.y2 * scaleY;

            const isAnomaly = det.is_anomaly;
            const color = isAnomaly ? '#f5222d' : '#52c41a';

            this.ctx.strokeStyle = color;
            this.ctx.lineWidth = 3;
            this.ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);

            this.ctx.fillStyle = color;
            this.ctx.font = 'bold 16px Arial';
            const label = `${det.class_name} ${(det.confidence * 100).toFixed(0)}%`;
            const labelWidth = this.ctx.measureText(label).width;

            this.ctx.fillRect(x1, y1 - 24, labelWidth + 10, 24);
            this.ctx.fillStyle = '#fff';
            this.ctx.fillText(label, x1 + 5, y1 - 6);
        });
    }

    updateResultsList(detections) {
        if (detections.length === 0) {
            this.resultsList.innerHTML = '<p class="no-data">暂无检测数据</p>';
            return;
        }

        const html = detections.map(det => `
            <div class="result-item ${det.is_anomaly ? 'anomaly' : ''}">
                <div class="result-info">
                    <span class="result-class">${this.getClassName(det.class_name)}</span>
                    <span class="result-confidence">置信度: ${(det.confidence * 100).toFixed(1)}%</span>
                </div>
                <span class="result-bbox">
                    位置: [${det.x1.toFixed(0)}, ${det.y1.toFixed(0)}]
                </span>
            </div>
        `).join('');

        this.resultsList.innerHTML = html;
    }

    getClassName(className) {
        const classMap = {
            'person': '人员',
            'flag': '旗帜',
            'stick': '棍棒',
            'knife': '刀具',
            'gun': '枪支',
            'backpack': '背包',
        };
        return classMap[className] || className;
    }

    updateStats() {
        this.statTotal.textContent = this.stats.total;
        this.statAnomalies.textContent = this.stats.anomalies;
        this.statPeople.textContent = this.stats.people;
        this.statFps.textContent = `${this.stats.fps} FPS`;

        if (this.stats.anomalies > 0) {
            this.statAnomalies.className = 'stat-value danger';
        } else {
            this.statAnomalies.className = 'stat-value warning';
        }
    }

    addAlert(count) {
        const alertHtml = `
            <div class="alert-item">
                <div class="alert-time">${new Date().toLocaleTimeString()}</div>
                <div class="alert-message">检测到 ${count} 个异常目标</div>
            </div>
        `;

        const noData = this.alertsList.querySelector('.no-data');
        if (noData) {
            this.alertsList.innerHTML = alertHtml;
        } else {
            this.alertsList.insertAdjacentHTML('afterbegin', alertHtml);

            const alerts = this.alertsList.querySelectorAll('.alert-item');
            if (alerts.length > 10) {
                alerts[alerts.length - 1].remove();
            }
        }

        this.systemStatus.textContent = '检测到异常!';
        this.systemStatus.className = 'status danger';

        setTimeout(() => {
            if (this.stats.anomalies === 0) {
                this.systemStatus.textContent = '系统正常';
                this.systemStatus.className = 'status normal';
            }
        }, 3000);
    }

    connectWebSocket(url) {
        this.ws = new WebSocket(`${this.backendWsBase}/api/ws/detect`);

        this.ws.onopen = () => {
            this.setStreamStatus('WebSocket已连接');
            this.startFrameProcessing();
        };

        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === 'results') {
                this.handleDetectionResults({
                    success: true,
                    detections: data.detections,
                    image_width: this.canvas.width,
                    image_height: this.canvas.height,
                });
            }
        };

        this.ws.onerror = (err) => {
            console.error('WebSocket error:', err);
            this.setStreamStatus('连接错误');
        };

        this.ws.onclose = () => {
            this.setStreamStatus('连接已关闭');
        };
    }

    takeScreenshot() {
        const screenshotCanvas = document.createElement('canvas');
        screenshotCanvas.width = this.canvas.width;
        screenshotCanvas.height = this.canvas.height;
        const ctx = screenshotCanvas.getContext('2d');

        ctx.drawImage(this.video, 0, 0, this.canvas.width, this.canvas.height);
        ctx.drawImage(this.canvas, 0, 0);

        const link = document.createElement('a');
        link.download = `screenshot_${Date.now()}.png`;
        link.href = screenshotCanvas.toDataURL('image/png');
        link.click();
    }

    updateTime() {
        const now = new Date();
        const timeStr = now.toLocaleString('zh-CN', {
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
        });
        document.getElementById('current-time').textContent = timeStr;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.monitor = new AnomalyMonitor();
});
